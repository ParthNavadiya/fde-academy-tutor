import asyncio
import httpx
from pydantic import ValidationError
from .domain import Invoice, Proposal, Review
from .providers import Adviser
from .rules import check_invoice
from .store import ReviewStore, fingerprint


class TenantDenied(PermissionError):
    pass


class ReviewService:
    def __init__(self, store: ReviewStore, adviser: Adviser, timeout=3.0, concurrency=1):
        if timeout <= 0 or not 1 <= concurrency <= 4:
            raise ValueError("invalid service limits")
        self.store, self.adviser = store, adviser
        self.timeout = timeout
        self.slots = asyncio.Semaphore(concurrency)

    async def review(self, tenant: str, invoice: Invoice) -> Review:
        if tenant != invoice.tenant:
            raise TenantDenied("tenant mismatch")
        async with self.slots:
            existing = await asyncio.to_thread(
                self.store.get, tenant, invoice.invoice_id, fingerprint(invoice)
            )
            if existing is not None:
                return existing

            facts = check_invoice(invoice)
            flags = list(facts.flags)
            status, provider_status = "review_required", "skipped"
            summary = "Deterministic checks require review"

            if not flags:
                try:
                    async with asyncio.timeout(self.timeout):
                        raw = await self.adviser.propose(facts, invoice.note)
                        proposal = Proposal.model_validate(raw)
                    provider_status = "ok"
                    summary = proposal.summary
                    if proposal.risk == "normal":
                        status = "suggested"
                    else:
                        flags.append("model_flag")
                except (TimeoutError, httpx.HTTPError, ValidationError,
                        ValueError, TypeError, KeyError, AttributeError):
                    provider_status = "failed"
                    flags.append("provider_failure")
                    summary = "Model unavailable or response invalid"

            result = Review(tenant=tenant, invoice_id=invoice.invoice_id,
                            status=status, calculated_paise=facts.calculated_paise,
                            flags=flags, provider_status=provider_status, summary=summary)
            return await asyncio.to_thread(self.store.save, invoice, result)

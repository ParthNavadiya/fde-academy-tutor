import argparse
import asyncio
from pathlib import Path
import uvicorn
from .api import create_app
from .domain import Invoice
from .ingest import load_invoice, iter_invoices
from .providers import FakeAdviser, OllamaAdviser
from .service import ReviewService
from .store import ReviewStore


def sample(invoice_id="INV-101", declared=7500, note="routine"):
    return Invoice.model_validate({
        "tenant": "a", "invoice_id": invoice_id, "currency": "INR",
        "lines": [{"quantity": 3, "unit_paise": 2500}],
        "declared_paise": declared, "note": note
    })


async def run(args, adviser):
    store = ReviewStore(args.db)
    service = ReviewService(store, adviser, timeout=30 if args.ollama_model else 3)
    if args.action == "demo":
        invoices = [sample(), sample("INV-102", 7400), sample("INV-103", note="urgent"), sample()]
    elif args.action == "review":
        invoices = [load_invoice(args.file)]
    else:
        invoices = iter_invoices(args.file)
    for invoice in invoices:
        result = await service.review(invoice.tenant, invoice)
        print(result.model_dump_json())
    if args.action == "demo":
        print("Stored reviews:", store.count())


def main():
    parser = argparse.ArgumentParser(description="Synthetic local invoice review lab")
    parser.add_argument("--db", type=Path, default=Path("data/invoice-review.sqlite3"))
    parser.add_argument("--ollama-model", help="Optional installed local model; synthetic data only")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("demo")
    for name in ("review", "batch"):
        command = commands.add_parser(name)
        command.add_argument("--file", type=Path, required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("--port", type=int, default=8010)
    args = parser.parse_args()
    adviser = OllamaAdviser(args.ollama_model) if args.ollama_model else FakeAdviser()
    if args.action == "serve":
        uvicorn.run(create_app(args.db, adviser, timeout=30 if args.ollama_model else 3),
                    host="127.0.0.1", port=args.port)
    else:
        asyncio.run(run(args, adviser))


if __name__ == "__main__":
    main()

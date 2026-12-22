"""Mock-only OOP reliability lab, no network or paid provider."""
class ModelUnavailableError(Exception):
    pass

class FakeProvider:
    def __init__(self, failures=0, label="primary"):
        self.failures=failures
        self.label=label
        self.calls=0

    def generate(self, prompt):
        self.calls+=1
        if self.calls<=self.failures:
            raise ModelUnavailableError("Model unavailable")
        return f"{self.label} fixture response: {prompt}"

class ReliableAssistant:
    def __init__(self, primary, fallback, attempts=3, sleep=lambda _:None):
        if attempts<1:
            raise ValueError("Positive attempt count required")
        self.primary,self.fallback,self.attempts,self.sleep=primary,fallback,attempts,sleep

    def ask(self, prompt):
        if not isinstance(prompt,str) or not prompt.strip():
            raise ValueError("Nonempty text required")
        for i in range(self.attempts):
            try:
                return {"provider":"primary","answer":self.primary.generate(prompt)}
            except ModelUnavailableError:
                if i+1<self.attempts:
                    self.sleep(min(2**i,8))
        try:
            return {"provider":"fallback","answer":self.fallback.generate(prompt)}
        except ModelUnavailableError:
            return {"provider":None,"answer":"Service temporarily unavailable; try again later."}

if __name__ == "__main__":
    primary=FakeProvider(2)
    backup=FakeProvider(label="fallback")
    demo=ReliableAssistant(primary,backup)
    assert demo.ask("Explain RAG")["provider"]=="primary"
    assert primary.calls==3
    demo=ReliableAssistant(FakeProvider(5),backup)
    assert demo.ask("Explain RAG")["provider"]=="fallback"
    demo=ReliableAssistant(FakeProvider(5),FakeProvider(5))
    assert demo.ask("Explain RAG")["provider"] is None
    print("Passed primary success, fallback and unavailable cases")

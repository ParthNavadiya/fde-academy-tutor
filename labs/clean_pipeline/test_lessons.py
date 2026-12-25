from itertools import islice
from inspect import signature
import pytest
from labs.clean_pipeline import lesson_1 as overview, lesson_2 as lazy
from labs.clean_pipeline import lesson_3 as decorators, lesson_4 as iteration
from labs.clean_pipeline import lesson_5 as wrappers, lesson_6 as extension
from labs.clean_pipeline import lesson_7 as principles, lesson_8 as project


def test_lazy_pipeline_and_trace(capsys):
    provider=overview.FakeSummarizer()
    stream=overview.ReviewService(provider).review_many(["Alpha beta"," ",None,"Gamma","unused"])
    assert provider.calls==0
    assert list(islice(stream,2))==["words: 2","words: 1"]
    assert provider.calls==2
    assert capsys.readouterr().out.splitlines()==["completed: review"]*2
    stream.close()


def test_empty_and_invalid_documents_skip():
    provider=overview.FakeSummarizer()
    assert list(overview.ReviewService(provider).review_many(["",None,3]))==[]
    assert provider.calls==0


def test_filter_consumption():
    seen=[]
    stream=lazy.iter_nonblank([" A "," ","B","C"],seen)
    assert seen==[]
    assert next(stream)=="A" and seen==[" A "]
    assert next(stream)=="B" and seen==[" A "," ","B"]
    assert list(stream)==["C"]
    assert seen==[" A "," ","B","C"]


@pytest.mark.parametrize("size,expected",[(1,[(0,),(1,),(2,),(3,),(4,)]),(2,[(0,1),(2,3),(4,)]),(3,[(0,1,2),(3,4)]),(10,[(0,1,2,3,4)])])
def test_batches(size,expected):
    assert list(lazy.batches(range(5),size))==expected


@pytest.mark.parametrize("size",[0,-1,True,2.0,"2"])
def test_batch_size_validation_is_lazy(size):
    stream=lazy.batches(range(5),size)
    with pytest.raises(ValueError):
        next(stream)


def test_empty_and_bounded_batches():
    assert list(lazy.batches([],2))==[]
    source=iter(range(10))
    stream=lazy.batches(source,2)
    assert next(stream)==(0,1) and next(source)==2
    stream.close()


def test_record_outcome_success_metadata():
    events=[]
    service=decorators.ReviewService(decorators.FakeSummarizer())
    wrapped=decorators.record_outcome(events)(service.review)
    assert wrapped(text="two words")=="words: 2"
    assert wrapped.__name__=="review" and wrapped.__wrapped__==service.review
    assert events==["start:review","success:review"]


def test_error_propagates():
    events=[]
    service=decorators.ReviewService(decorators.FailingSummarizer())
    with pytest.raises(RuntimeError,match="provider unavailable"):
        decorators.record_outcome(events)(service.review)("hello")
    assert events==["start:review","error:review"]


def test_invalid_text_no_provider_call():
    class Spy:
        calls=0
        def summarize(self,text):
            self.calls+=1
            return "ok"
    provider=Spy()
    events=[]
    with pytest.raises(ValueError):
        decorators.record_outcome(events)(decorators.ReviewService(provider).review)(" ")
    assert provider.calls==0 and events==["start:review","error:review"]


def test_iterable_exhaustion():
    values=["A","B"]
    a,b=iter(values),iter(values)
    assert next(a)==next(b)=="A"
    assert next(a)=="B"
    assert next(a,"end")=="end"
    with pytest.raises(StopIteration):
        next(a)
    stream=iteration.document_ids()
    assert iter(stream) is stream
    assert list(stream)==["A","B"] and list(stream)==[]
    assert list(iteration.document_ids())==["A","B"]


@pytest.mark.parametrize("consume",["close","exhaustion"])
def test_generator_cleanup(consume):
    events=[]
    stream=iteration.tracked(events)
    assert events==[]
    assert next(stream)=="first"
    if consume=="close":
        stream.close()
    else:
        assert list(stream)==["second"]
    assert events==["opened","closed"]


def test_never_started_generator_close():
    events=[]
    stream=iteration.tracked(events)
    stream.close()
    assert events==[]


def test_wrapper_forwarding_and_metadata():
    assert wrappers.summarize("one two")=="Review: 2 words"
    assert wrappers.summarize(text="one two",prefix="Result")=="Result: 2 words"
    assert wrappers.summarize.__name__=="summarize"
    assert wrappers.summarize.__doc__=="Return a local word-count summary."
    assert signature(wrappers.summarize)==signature(wrappers.summarize.__wrapped__)


@pytest.mark.parametrize("args,kwargs,error",[((" ",),{},ValueError),((1,),{},ValueError),((),{},TypeError),(("one",),{"text":"two"},TypeError),(("one",),{"unknown":"x"},TypeError)])
def test_wrapper_rejections(args,kwargs,error):
    calls=[]
    @wrappers.requires_text(3)
    def fn(text,*,prefix="Review"):
        calls.append(text)
        return prefix
    with pytest.raises(error):
        fn(*args,**kwargs)
    assert calls==[]


@pytest.mark.parametrize("size",[0,True,-1,"3"])
def test_bad_decorator_configuration(size):
    with pytest.raises(ValueError):
        wrappers.requires_text(size)


def test_missing_text_parameter():
    with pytest.raises(TypeError):
        @wrappers.requires_text(3)
        def fn(other):
            return other


def test_default_text_and_result():
    @wrappers.requires_text(3)
    def fn(text="abc"):
        return text
    @wrappers.requires_text(3)
    def invalid(text=" "):
        return text
    assert fn()=="abc"
    with pytest.raises(ValueError):
        invalid()


def test_registry_extension_and_isolation():
    registry={"text":extension.TextParser(),"csv":extension.CsvParser()}
    original=extension.ProcessingService(registry)
    registry["pipe"]=extension.PipeParser()
    extended=extension.ProcessingService(registry)
    assert original.process("text","A\n\nB")=="records: 2"
    assert original.process("csv","A,1\nB,2")=="records: 2"
    assert extended.process("pipe","A | B | C")=="records: 3"
    with pytest.raises(ValueError):
        original.process("pipe","A")
    with pytest.raises(TypeError):
        original.process("text",None)


def test_csv_quoted_multiline():
    assert extension.CsvParser().parse('"A, B",1\n"line\nbreak",2')==["A, B | 1","line\nbreak | 2"]


@pytest.mark.parametrize("provider",[principles.CountSummarizer(),principles.PrefixSummarizer()])
def test_provider_contract(provider):
    result=principles.ReviewService(provider).review("alpha beta")
    assert isinstance(result,str) and result.strip()


@pytest.mark.parametrize("output",[None,"", " ",42])
def test_provider_result_contract_violation(output):
    class Bad:
        def summarize(self,text):
            return output
    with pytest.raises(ValueError):
        principles.ReviewService(Bad()).review("alpha")


def test_bad_provider_and_blank_input():
    with pytest.raises(ValueError):
        principles.ReviewService(principles.BrokenSummarizer()).review("alpha")
    class NeverCalled:
        def summarize(self,text):
            pytest.fail("invalid text should be rejected first")
    with pytest.raises(ValueError):
        principles.ReviewService(NeverCalled()).review(" ")


@pytest.mark.parametrize("tenant,doc,text",[("","D1","x"),("a"," ","x"),("a","D1"," "),("a"*65,"D1","x"),("a","D1","x"*10001),(True,"D1","x"),("a","D1",None)])
def test_request_validation(tenant,doc,text):
    with pytest.raises(ValueError):
        project.ReviewRequest(tenant,doc,text)


def test_capstone_replay_scope_conflict_and_lazy():
    provider,repo=project.RecordingSummarizer(),project.MemoryRepository()
    service=project.ReviewService(provider,repo)
    a=project.ReviewRequest("a","D1","alpha beta")
    b=project.ReviewRequest("b","D1","gamma")
    stream=service.review_many([a,a,b])
    assert provider.calls==0 and repo.rows=={}
    first=next(stream)
    assert first.summary=="words: 2" and provider.calls==1
    assert next(stream)==first and provider.calls==1
    assert next(stream).summary=="words: 1" and provider.calls==2
    assert list(stream)==[]
    with pytest.raises(ValueError,match="different content"):
        service.review(project.ReviewRequest("a","D1","changed"))
    assert provider.calls==2 and len(repo.rows)==2
    assert repo.get("a","D1")==first


@pytest.mark.parametrize("output",[None,""," ",1])
def test_capstone_invalid_output_not_saved(output):
    class Bad:
        def summarize(self,text):
            return output
    repo=project.MemoryRepository()
    with pytest.raises(ValueError,match="invalid provider response"):
        project.ReviewService(Bad(),repo).review(project.ReviewRequest("a","D1","abc"))
    assert repo.rows=={}


def test_capstone_provider_exception_not_saved_and_stops_stream():
    class Bad:
        def summarize(self,text):
            raise RuntimeError("provider failed")
    repo=project.MemoryRepository()
    stream=project.ReviewService(Bad(),repo).review_many([project.ReviewRequest("a","D1","x"),project.ReviewRequest("a","D2","y")])
    with pytest.raises(RuntimeError):
        next(stream)
    assert repo.rows=={} and list(stream)==[]


def test_capstone_exact_content_and_request_immutability():
    from dataclasses import FrozenInstanceError
    a=project.ReviewRequest("a","D1","word")
    b=project.ReviewRequest("a","D1","word ")
    assert a.fingerprint()!=b.fingerprint()
    with pytest.raises(FrozenInstanceError):
        a.text="changed"

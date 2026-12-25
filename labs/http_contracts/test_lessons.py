import asyncio

import httpx
import pytest

from . import lesson_1 as one, lesson_2 as two, lesson_3 as three, lesson_4 as four


def run(app, scenario, headers=None):
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://test", headers=headers) as client:
            await scenario(client)
    asyncio.run(go())


@pytest.mark.parametrize("path,status,code", [
    ("/v1/invoices/42?include=summary", 200, None),
    ("/v1/invoices/42", 400, "invalid_query"),
    ("/v1/invoices/42?include=details", 400, "invalid_query"),
    ("/v1/invoices/999?include=summary", 404, "not_found"),
])
def test_fake_http_exchange(path, status, code):
    with httpx.Client(transport=httpx.MockTransport(one.invoice_service),
                      base_url="https://erp.example") as client:
        request = client.build_request("GET", path, headers={"Accept":"application/json"})
        assert request.content == b""
        assert request.headers["accept"] == "application/json"
        response = client.send(request)
        assert response.status_code == status
        assert response.headers["content-type"] == "application/json"
        if code:
            assert response.json()["error"]["code"] == code
            with pytest.raises(httpx.HTTPStatusError) as error:
                response.raise_for_status()
            assert error.value.response.status_code == status
        else:
            assert response.json() == {"id":42,"amount_cents":5000,"status":"review"}
            assert response.headers["x-request-id"] == "req-101"


def test_transport_failure_has_no_response():
    with httpx.Client(transport=httpx.MockTransport(one.timeout_service),
                      base_url="https://erp.example") as client:
        with pytest.raises(httpx.ReadTimeout) as error:
            client.get("/v1/invoices/42")
        assert error.value.request.url.path == "/v1/invoices/42"
        assert not hasattr(error.value, "response")


def test_crud_and_idempotency():
    async def scenario(client):
        body={"amount_cents":5000,"memo":"Initial"}
        a=await client.post("/invoices",json=body)
        b=await client.post("/invoices",json=body)
        assert (a.status_code,b.status_code)==(201,201)
        assert a.headers["location"]=="/invoices/1"
        assert b.headers["location"]=="/invoices/2"
        assert (await client.get(a.headers["location"])).json()=={"id":1,**body}
        replacement={"amount_cents":7000,"memo":"Corrected"}
        for _ in range(2):
            response=await client.put("/invoices/1",json=replacement)
            assert response.status_code==200
            assert response.json()=={"id":1,**replacement}
        for _ in range(2):
            response=await client.patch("/invoices/1",json={"memo":"Reviewed"})
            assert response.json()=={"id":1,"amount_cents":7000,"memo":"Reviewed"}
        response=await client.delete("/invoices/1")
        assert response.status_code==204 and response.content==b""
        assert (await client.delete("/invoices/1")).status_code==404
        assert (await client.get("/invoices/1")).status_code==404
        assert (await client.get("/invoices")).json()==[{"id":2,**body}]
        c=await client.post("/invoices",json=body)
        assert c.json()["id"]==3
    run(two.create_app(),scenario)


@pytest.mark.parametrize("method,payload", [
    ("POST", {"amount_cents":"5000","memo":"A"}),
    ("POST", {"amount_cents":True,"memo":"A"}),
    ("POST", {"amount_cents":-1,"memo":"A"}),
    ("POST", {"amount_cents":1000000001,"memo":"A"}),
    ("POST", {"amount_cents":5000,"memo":""}),
    ("POST", {"amount_cents":5000,"memo":"a"*81}),
    ("POST", {"amount_cents":5000,"memo":"A","id":4}),
    ("PUT", {"memo":"A"}),
    ("PUT", {"amount_cents":5000}),
    ("PATCH", {"amount_cents":5000}),
    ("PATCH", {"memo":"A","amount_cents":5000}),
    ("PATCH", {"memo":None}),
    ("PATCH", {}),
])
def test_crud_invalid_requests_do_not_mutate(method,payload):
    async def scenario(client):
        original={"amount_cents":1000,"memo":"Original"}
        assert (await client.post("/invoices",json=original)).status_code==201
        target="/invoices" if method=="POST" else "/invoices/1"
        response=await client.request(method,target,json=payload)
        assert response.status_code==422
        assert (await client.get("/invoices")).json()==[{"id":1,**original}]
    run(two.create_app(),scenario)


@pytest.mark.parametrize("method,body", [("GET",None),("PUT",{"amount_cents":1,"memo":"A"}),("PATCH",{"memo":"A"}),("DELETE",None)])
def test_missing_resources(method,body):
    async def scenario(client):
        response=await client.request(method,"/invoices/999",json=body)
        assert response.status_code==404
        assert (await client.get("/invoices")).json()==[]
    run(two.create_app(),scenario)


def test_http_method_not_allowed():
    async def scenario(client):
        response=await client.delete("/invoices")
        assert response.status_code==405
        assert "GET" in response.headers["allow"] or "POST" in response.headers["allow"]
    run(two.create_app(),scenario)


@pytest.mark.parametrize("offset,limit,ids,next_offset",[
    (0,2,[1,2],2),(2,2,[3],None),(0,1,[1],1),(1,1,[2],2),
    (0,50,[1,2,3],None),(3,2,[],None),(99,2,[],None)
])
def test_versioned_pagination(offset,limit,ids,next_offset):
    async def scenario(client):
        params={"offset":offset,"limit":limit}
        a=await client.get("/v1/invoices",params=params)
        b=await client.get("/v2/invoices",params=params)
        assert a.status_code==b.status_code==200
        assert a.json()=={"items":[{"id":i,"amount_cents":i*1000,"memo":f"Invoice {i}"} for i in ids],"total":3,"next_offset":next_offset}
        assert b.json()=={"data":[{"id":i,"amount":{"value_minor":i*1000,"currency":"USD"},"memo":f"Invoice {i}"} for i in ids],"page":{"total":3,"next_offset":next_offset}}
    run(three.create_app(),scenario)


@pytest.mark.parametrize("params",[{"offset":-1},{"limit":0},{"limit":51},{"offset":"abc"},{"limit":"1.5"}])
def test_invalid_pagination(params):
    async def scenario(client):
        response=await client.get("/v1/invoices",params=params)
        assert response.status_code==422
        assert response.json()["error"]=={"code":"invalid_request","message":"Request violates the contract","request_id":"r-1"}
        assert response.headers["x-request-id"]=="r-1"
    run(three.create_app(),scenario,{"X-Request-ID":"r-1"})


@pytest.mark.parametrize("kwargs,status,code",[
    ({"content":"foo","headers":{"Content-Type":"text/plain"}},415,"unsupported_media_type"),
    ({"content":"{}"},415,"unsupported_media_type"),
    ({"content":"{","headers":{"Content-Type":"application/json"}},400,"invalid_json"),
    ({"json":{"amount_cents":"5000","memo":"A"}},422,"invalid_request"),
    ({"json":{"amount_cents":True,"memo":"A"}},422,"invalid_request"),
    ({"json":{"amount_cents":-1,"memo":"A"}},422,"invalid_request"),
    ({"json":{"amount_cents":5000,"memo":"A","unknown":True}},422,"invalid_request"),
    ({"json":{"memo":"A"}},422,"invalid_request"),
])
def test_error_contract_does_not_mutate(kwargs,status,code):
    async def scenario(client):
        response=await client.post("/v1/invoices",**kwargs)
        assert response.status_code==status
        error=response.json()["error"]
        assert set(error)=={"code","message","request_id"}
        assert error["code"]==code and error["request_id"]=="req-1"
        assert response.headers["x-request-id"]=="req-1"
        assert (await client.get("/v1/invoices")).json()["total"]==3
    run(three.create_app(),scenario,{"X-Request-ID":"req-1"})


def test_versioned_create_and_read():
    async def scenario(client):
        response=await client.post("/v1/invoices",content='{"amount_cents":0,"memo":"Free"}',headers={"Content-Type":"Application/JSON; charset=utf-8"})
        assert response.status_code==201
        assert response.headers["location"]=="/v1/invoices/4"
        assert (await client.get(response.headers["location"])).json()=={"id":4,"amount_cents":0,"memo":"Free"}
        assert (await client.get("/v2/invoices",params={"offset":3})).json()["data"]==[{"id":4,"amount":{"value_minor":0,"currency":"USD"},"memo":"Free"}]
        missing=await client.get("/v1/invoices/999")
        assert missing.status_code==404
        assert missing.json()["error"]["code"]=="not_found"
    run(three.create_app(),scenario)


@pytest.mark.parametrize("headers",[{},{"X-Request-ID":"bad id"},{"X-Request-ID":"x"*65}])
def test_generated_correlation_id(headers):
    async def scenario(client):
        response=await client.get("/v1/invoices",params={"limit":0})
        generated=response.headers["x-request-id"]
        assert len(generated)==32
        assert generated==response.json()["error"]["request_id"]
        assert all(c in "0123456789abcdef" for c in generated)
    run(three.create_app(),scenario,headers)


@pytest.mark.parametrize("value,tags",[
    ('"v1"',['"v1"']),('W/"v1"',['W/"v1"']),
    ('  "x" , W/"v1"  ',['"x"','W/"v1"']),
    ('"a,b","v1"',['"a,b"','"v1"']),('*',['*']),
    (' , "x", , "v1", ',['"x"','"v1"']),('""',['""'])
])
def test_entity_tag_parser(value,tags):
    assert four.parse_tags(value)==tags


@pytest.mark.parametrize("value",["",", ,","v1",'"v1','"v 1"','"v1" "v2"','*,"v1"','w/"v1"','"v1" junk','"x"*','"'+'a'*4096+'"'])
def test_invalid_entity_tags(value):
    with pytest.raises(ValueError):
        four.parse_tags(value)


@pytest.mark.parametrize("header,status",[
    ('"v1"',304),('W/"v1"',304),('"v2"',200),
    ('"other", W/"v1"',304),('"a,b","v1"',304),('*',304),('bad',400)
])
def test_if_none_match_read(header,status):
    async def scenario(client):
        response=await client.get("/invoices/1",headers={"If-None-Match":header})
        assert response.status_code==status
        if status==304:
            assert response.content==b"" and response.headers["etag"]=='"v1"'
        elif status==200:
            assert response.json()=={"id":1,"memo":"Initial","version":1}
    run(four.create_app(),scenario)


@pytest.mark.parametrize("header,status",[
    (None,428),('"v2"',412),('W/"v1"',412),('bad',400),
    ('"v1"',200),('"other","v1"',200),('"a,b","v1"',200),('*',200)
])
def test_if_match_write(header,status):
    async def scenario(client):
        headers={} if header is None else {"If-Match":header}
        response=await client.put("/invoices/1",json={"memo":"A"},headers=headers)
        assert response.status_code==status
        read=await client.get("/invoices/1")
        if status==200:
            assert "etag" not in response.headers
            assert read.json()["memo"]=="A" and read.headers["etag"]=='"v2"'
        else:
            assert read.json()["memo"]=="Initial" and read.headers["etag"]=='"v1"'
            assert response.headers["cache-control"]=="no-store"
    run(four.create_app(),scenario)


def test_optimistic_concurrency_and_idempotent_state():
    async def scenario(client):
        a=await client.get("/invoices/1")
        b=await client.get("/invoices/1")
        assert a.headers["etag"]==b.headers["etag"]=='"v1"'
        first,second=await asyncio.gather(
            client.put("/invoices/1",json={"memo":"A"},headers={"If-Match":a.headers["etag"]}),
            client.put("/invoices/1",json={"memo":"B"},headers={"If-Match":b.headers["etag"]}),
        )
        assert sorted([first.status_code,second.status_code])==[200,412]
        final=await client.get("/invoices/1")
        winning=first.json()["memo"] if first.status_code==200 else second.json()["memo"]
        assert final.json()=={"id":1,"memo":winning,"version":2}
        same=await client.put("/invoices/1",json={"memo":winning},headers={"If-Match":final.headers["etag"]})
        assert same.status_code==200 and same.json()["version"]==2
        assert (await client.get("/invoices/1")).headers["etag"]=='"v2"'
    run(four.create_app(),scenario)


def test_combined_preconditions_and_invalid_body():
    async def scenario(client):
        response=await client.get("/invoices/1",headers={"If-Match":'"v2"',"If-None-Match":'"v1"'})
        assert response.status_code==412
        response=await client.put("/invoices/1",headers={"If-Match":'"v1"',"If-None-Match":'W/"v1"'},json={"memo":"A"})
        assert response.status_code==412
        response=await client.put("/invoices/1",headers={"If-Match":'"v1"'},json={"memo":""})
        assert response.status_code==422
        assert (await client.get("/invoices/1")).json()=={"id":1,"memo":"Initial","version":1}
    run(four.create_app(),scenario)


def test_multiple_conditional_header_fields():
    async def scenario(client):
        response=await client.get("/invoices/1",headers=[("If-None-Match",'"another"'),("If-None-Match",'"v1"')])
        assert response.status_code==304
    run(four.create_app(),scenario)

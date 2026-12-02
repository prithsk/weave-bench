from budgetkit.parse import parse_csv

KEYS = {"id", "ts", "desc", "amount_cents", "category"}

def one(text):
    rows = parse_csv(text)
    assert len(rows) == 1 and set(rows[0]) >= KEYS
    return rows[0]

def test_bom():
    r = one("﻿id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,A,100,food\n")
    assert r["id"] == "1" and r["amount_cents"] == 100

def test_crlf():
    r = one("id,ts,desc,amount_cents,category\r\n1,2026-03-04T12:00:00-06:00,A,100,food\r\n")
    assert r["category"] == "food" and r["amount_cents"] == 100

def test_header_order_case_spaces_and_extra_columns():
    r = one(" Category ,AMOUNT_CENTS, Memo ,Desc,TS, ID \nfood,250,ignored,Lunch,2026-03-04T12:00:00-06:00,7\n")
    assert r == {"id": "7", "ts": "2026-03-04T12:00:00-06:00", "desc": "Lunch", "amount_cents": 250, "category": "food"} or \
        {k: r[k] for k in KEYS} == {"id": "7", "ts": "2026-03-04T12:00:00-06:00", "desc": "Lunch", "amount_cents": 250, "category": "food"}

def test_doubled_quotes_inside_quotes():
    r = one('id,ts,desc,amount_cents,category\n1,2026-03-04T12:00:00-06:00,"The ""Best"" Cafe, Austin",450,food\n')
    assert r["desc"] == 'The "Best" Cafe, Austin'

def test_spaces_around_unquoted_values():
    r = one("id,ts,desc,amount_cents,category\n 1 , 2026-03-04T12:00:00-06:00 , Bus pass , 250 , transit \n")
    assert (r["id"], r["ts"], r["desc"], r["amount_cents"], r["category"]) == ("1", "2026-03-04T12:00:00-06:00", "Bus pass", 250, "transit")

def test_dollar_amounts_exact():
    text = "id,ts,desc,amount,category\n" + "\n".join([
        "1,2026-03-04T12:00:00-06:00,A,12.34,food", "2,2026-03-04T12:00:00-06:00,B,-0.5,food",
        "3,2026-03-04T12:00:00-06:00,C,0.29,food", "4,2026-03-04T12:00:00-06:00,D,1.005,food",
        "5,2026-03-04T12:00:00-06:00,E,1.015,food", "6,2026-03-04T12:00:00-06:00,F,7,food"])
    got = [r["amount_cents"] for r in parse_csv(text)]
    assert got == [1234, -50, 29, 100, 102, 700]
    assert all(type(x) is int for x in got)

def test_blank_lines_anywhere():
    rows = parse_csv("\n\nid,ts,desc,amount_cents,category\n\n1,2026-03-04T12:00:00-06:00,A,100,food\n   \n2,2026-03-05T12:00:00-06:00,B,200,food\n\n")
    assert [r["id"] for r in rows] == ["1", "2"]

def test_everything_together():
    text = ("﻿ Amount , id ,Category,Desc ,TS,Notes\r\n\r\n"
            '-12.345, 9 ,"food, misc","Say ""hi""",2026-03-04T12:00:00-06:00,x\r\n')
    r = one(text)
    assert {k: r[k] for k in KEYS} == {"id": "9", "ts": "2026-03-04T12:00:00-06:00", "desc": 'Say "hi"', "amount_cents": -1234, "category": "food, misc"}

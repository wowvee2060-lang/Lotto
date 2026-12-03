#!/usr/bin/env python3
"""
โปรแกรมสุ่มเลขหวย (ไทย / ลาว)
- สุ่ม 2 ตัว 20 ชุด และ 3 ตัว 20 ชุด
- อ่านสถิติย้อนหลังจาก thai_history.csv / lao_history.csv (โฟลเดอร์เดียวกับสคริปต์)
  แล้วสุ่มแบบถ่วงน้ำหนักตามความถี่ที่เคยออก (น้ำหนัก = ความถี่ + 1)
- ใช้ --no-history เพื่อสุ่มแบบเท่ากันทุกเลข

วิธีใช้:
    python lotto.py thai
    python lotto.py lao
    python lotto.py both
    python lotto.py both --seed 42
    python lotto.py both --no-history
"""
import argparse
import csv
import os
import random
from collections import Counter

SETS = 20
HERE = os.path.dirname(os.path.abspath(__file__))

# ไฟล์ข้อมูลและคอลัมน์ที่ใช้นับสถิติของแต่ละประเภท
CONFIG = {
    "thai": {
        "name": "หวยไทย",
        "file": "thai_history.csv",
        "cols2": ["last2"],
        "cols3": ["front3_a", "front3_b", "last3_a", "last3_b"],
    },
    "lao": {
        "name": "หวยลาว",
        "file": "lao_history.csv",
        "cols2": ["two"],
        "cols3": ["three"],
    },
}


def load_history(path, cols, digits):
    """นับความถี่ของเลขจากคอลัมน์ที่ระบุ; คืน (Counter, จำนวนงวด)"""
    counter, draws = Counter(), 0
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                draws += 1
                for c in cols:
                    val = (row.get(c) or "").strip()
                    if val.isdigit():
                        counter[val.zfill(digits)] += 1
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {path} -> สุ่มแบบเท่ากันทุกเลข")
    return counter, draws


def pick_numbers(digits, count, history=None):
    space = [str(n).zfill(digits) for n in range(10 ** digits)]
    weights = [(history.get(n, 0) + 1) if history else 1 for n in space]
    chosen = set()
    while len(chosen) < count:
        chosen.add(random.choices(space, weights=weights, k=1)[0])
    return sorted(chosen)


def show(title, numbers):
    print(f"\n=== {title} ===")
    for i in range(0, len(numbers), 5):
        print("  " + "   ".join(numbers[i:i + 5]))


def top(counter, n=5):
    return ", ".join(f"{k}({v})" for k, v in counter.most_common(n))


def run(lottery, use_history):
    cfg = CONFIG[lottery]
    h2 = h3 = None
    if use_history:
        path = os.path.join(HERE, cfg["file"])
        h2, draws = load_history(path, cfg["cols2"], 2)
        h3, _ = load_history(path, cfg["cols3"], 3)
        if draws:
            print(f"\n[{cfg['name']}] สถิติย้อนหลัง {draws} งวด")
            print(f"  2 ตัวที่ออกบ่อย: {top(h2)}")
            print(f"  3 ตัวที่ออกบ่อย: {top(h3)}")
        h2, h3 = h2 or None, h3 or None

    show(f"{cfg['name']} - เลข 2 ตัว {SETS} ชุด", pick_numbers(2, SETS, h2))
    show(f"{cfg['name']} - เลข 3 ตัว {SETS} ชุด", pick_numbers(3, SETS, h3))


def main():
    ap = argparse.ArgumentParser(description="สุ่มเลขหวยไทย/ลาว")
    ap.add_argument("lottery", choices=["thai", "lao", "both"])
    ap.add_argument("--no-history", action="store_true", help="ไม่ใช้สถิติ สุ่มเท่ากันทุกเลข")
    ap.add_argument("--seed", type=int, help="กำหนด seed เพื่อให้ได้ผลซ้ำได้")
    args = ap.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    for lot in (["thai", "lao"] if args.lottery == "both" else [args.lottery]):
        run(lot, not args.no_history)

    print("\n* ผลสลากแต่ละงวดเป็นอิสระต่อกัน เลขที่สุ่มได้ไม่มีโอกาสถูกมากกว่าเลขอื่น")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Q1: Encrypt, decrypt, verify per assignment rules.

Rules:
- Lowercase:
  a–m  : shift forward by (shift1 * shift2)
  n–z  : shift backward by (shift1 + shift2)
- Uppercase:
  A–M  : shift backward by shift1
  N–Z  : shift forward by (shift2 ** 2)
- Non-letters unchanged.

Program flow:
1) Prompt for shift1, shift2
2) Encrypt raw_text.txt -> encrypted_text.txt
3) Decrypt encrypted_text.txt -> decrypted_text.txt
4) Compare raw vs decrypted, print verification result
"""

from typing import Tuple

RAW = "raw_text.txt"
ENC = "encrypted_text.txt"
DEC = "decrypted_text.txt"


def shift_char(c: str, shift: int) -> str:
    if "a" <= c <= "z":
        base = ord("a")
        return chr((ord(c) - base + shift) % 26 + base)
    if "A" <= c <= "Z":
        base = ord("A")
        return chr((ord(c) - base + shift) % 26 + base)
    return c


def encrypt_char(c: str, shift1: int, shift2: int) -> str:
    if "a" <= c <= "z":
        return shift_char(c, shift1 * shift2) if c <= "m" else shift_char(c, -(shift1 + shift2))
    if "A" <= c <= "Z":
        return shift_char(c, -shift1) if c <= "M" else shift_char(c, shift2 ** 2)
    return c


def decrypt_char_best_effort(c: str, shift1: int, shift2: int) -> str:
    """
    Best-effort inverse given that the mapping can be non-bijective.
    Try candidates from both halves and keep the one that re-encrypts to c.
    """
    if not c.isalpha():
        return c

    candidates = []
    if "a" <= c <= "z":
        cand1 = shift_char(c, -(shift1 * shift2))   # assume original a..m
        if "a" <= cand1 <= "m":
            candidates.append(cand1)
        cand2 = shift_char(c, (shift1 + shift2))    # assume original n..z
        if "n" <= cand2 <= "z":
            candidates.append(cand2)
    else:
        cand1 = shift_char(c, shift1)               # assume original A..M
        if "A" <= cand1 <= "M":
            candidates.append(cand1)
        cand2 = shift_char(c, -(shift2 ** 2))       # assume original N..Z
        if "N" <= cand2 <= "Z":
            candidates.append(cand2)

    for cand in candidates:
        if encrypt_char(cand, shift1, shift2) == c:
            return cand
    return candidates[0] if candidates else c


def encrypt_text(s: str, shift1: int, shift2: int) -> str:
    return "".join(encrypt_char(ch, shift1, shift2) for ch in s)


def decrypt_text(s: str, shift1: int, shift2: int) -> str:
    return "".join(decrypt_char_best_effort(ch, shift1, shift2) for ch in s)


def encrypt_file(shift1: int, shift2: int) -> Tuple[str, str]:
    with open(RAW, "r", encoding="utf-8") as f:
        raw = f.read()
    enc = encrypt_text(raw, shift1, shift2)
    with open(ENC, "w", encoding="utf-8") as f:
        f.write(enc)
    return raw, enc


def decrypt_file(shift1: int, shift2: int) -> Tuple[str, str]:
    with open(ENC, "r", encoding="utf-8") as f:
        enc = f.read()
    dec = decrypt_text(enc, shift1, shift2)
    with open(DEC, "w", encoding="utf-8") as f:
        f.write(dec)
    return enc, dec


def verify() -> bool:
    with open(RAW, "r", encoding="utf-8") as a, open(DEC, "r", encoding="utf-8") as b:
        return a.read() == b.read()


def main():
    try:
        shift1 = int(input("Enter shift1: ").strip())
        shift2 = int(input("Enter shift2: ").strip())
    except Exception:
        print("Invalid inputs. Please enter integers for shift1 and shift2.")
        return

    encrypt_file(shift1, shift2)
    print(f"Encrypted -> {ENC}")
    decrypt_file(shift1, shift2)
    print(f"Decrypted -> {DEC}")

    ok = verify()
    print("Verification:", "SUCCESS" if ok else "FAILED")


if __name__ == "__main__":
    main()

import time
from base64 import b64encode, b64decode
from math import prod, gcd
from typing import Union
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes


def generate_key_pair(size: int = 3072):
    key_pair = RSA.generate(size)
    private_key = key_pair.export_key()
    public_key = key_pair.public_key().export_key()
    return public_key, private_key


def get_header(data: bytes, sep: Union[bytes, str] = b';') -> bytes:
    if isinstance(sep, str):
        sep = sep.encode('utf-8')
    header, *_ = [b64decode(i) for i in data.split(sep)]
    return header


def encrypt_rsa(data: Union[bytes, str], public_key_path: str, header: Union[bytes, str] = b'', sep: Union[bytes, str] = b';') -> bytes:
    if isinstance(data, str):
        data = data.encode('utf-8')
    if isinstance(header, str):
        header = header.encode('utf-8')
    if isinstance(sep, str):
        sep = sep.encode('utf-8')
    with open(public_key_path, 'rb') as file:
        public_key = file.read()
    cipher = PKCS1_OAEP.new(RSA.import_key(public_key))
    encrypted = cipher.encrypt(data)
    return sep.join(b64encode(i) for i in [header, encrypted])


def decrypt_rsa(data: bytes, private_key_path: str, sep: Union[bytes, str] = b';') -> tuple[bytes, bytes]:
    if isinstance(sep, str):
        sep = sep.encode('utf-8')
    header, encrypted = [b64decode(i) for i in data.split(sep)]
    with open(private_key_path, 'rb') as file:
        private_key = file.read()
    cipher = PKCS1_OAEP.new(RSA.import_key(private_key))
    decrypted = cipher.decrypt(encrypted)
    return header, decrypted


def encrypt_aes(data: Union[bytes, str], public_key_path: str, header: Union[bytes, str] = b'', sep: Union[bytes, str] = b';', key_size: int = 16) -> bytes:
    if isinstance(data, str):
        data = data.encode('utf-8')
    if isinstance(header, str):
        header = header.encode('utf-8')
    if isinstance(sep, str):
        sep = sep.encode('utf-8')
    aes_key = get_random_bytes(key_size)
    aes_key_encrypted = encrypt_rsa(aes_key, public_key_path)
    cipher = AES.new(aes_key, AES.MODE_GCM)
    encrypted, tag = cipher.encrypt_and_digest(data)
    return sep.join(b64encode(i) for i in [header, aes_key_encrypted, cipher.nonce, tag, encrypted])


def decrypt_aes(data: bytes, private_key_path: str, sep: Union[bytes, str] = b';') -> tuple[bytes, bytes]:
    if isinstance(sep, str):
        sep = sep.encode('utf-8')
    header, aes_key_encrypted, nonce, tag, encrypted = [b64decode(i) for i in data.split(sep)]
    _, aes_key = decrypt_rsa(aes_key_encrypted, private_key_path)
    cipher = AES.new(aes_key, AES.MODE_GCM, nonce)
    decrypted = cipher.decrypt_and_verify(encrypted, tag)
    return header, decrypted


def crt_solve(remainders: list, moduli: list) -> dict:
    if len(remainders) != len(moduli) or len(moduli) < 2:
        raise ValueError("Enter at least 2 remainders and the same number of moduli")
    for i in range(len(moduli)):
        if moduli[i] < 2:
            raise ValueError("Moduli must be 2 or more")
        for j in range(i + 1, len(moduli)):
            if gcd(moduli[i], moduli[j]) != 1:
                raise ValueError(f"{moduli[i]} and {moduli[j]} are not coprime")

    big_m = prod(moduli)
    x = 0
    steps = []
    for r, m in zip(remainders, moduli):
        mi = big_m // m
        yi = pow(mi, -1, m)
        x += r * mi * yi
        steps.append((r, m, mi, yi))
    x %= big_m
    checks = [x % m == r % m for r, m in zip(remainders, moduli)]
    return {'x': x, 'M': big_m, 'steps': steps, 'checks': checks}


def crt_compare(private_key_path: str, iterations: int = 20) -> dict:
    with open(private_key_path, 'rb') as file:
        key = RSA.import_key(file.read())
    n, e, d, p, q = int(key.n), int(key.e), int(key.d), int(key.p), int(key.q)
    dp = d % (p - 1)
    dq = d % (q - 1)
    qinv = pow(q, -1, p)
    message = int.from_bytes(get_random_bytes((n.bit_length() - 1) // 8), 'big')
    c = pow(message, e, n)

    start = time.perf_counter()
    for _ in range(iterations):
        plain = pow(c, d, n)
    t_normal = time.perf_counter() - start

    start = time.perf_counter()
    for _ in range(iterations):
        m1 = pow(c, dp, p)
        m2 = pow(c, dq, q)
        h = (qinv * (m1 - m2)) % p
        crt = m2 + h * q
    t_crt = time.perf_counter() - start

    return {
        'bits': n.bit_length(),
        'dp': dp,
        'dq': dq,
        'qinv': qinv,
        'm1': m1,
        'm2': m2,
        'h': h,
        'plain': plain,
        'crt': crt,
        'check_p': crt % p == m1,
        'check_q': crt % q == m2,
        'iterations': iterations,
        't_normal': t_normal,
        't_crt': t_crt,
    }

import io
import os
import subprocess
import sys
from math import gcd

from PIL import Image, ImageChops

import crypto
import stego

IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')


def thumbnail_bytes(path: str, size: tuple = (170, 170)) -> bytes:
    with Image.open(path) as image:
        image = image.convert('RGB')
        image.thumbnail(size)
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
    return buffer.getvalue()


def blank_png(size: tuple = (170, 170)) -> bytes:
    buffer = io.BytesIO()
    Image.new('RGB', size, (0, 0, 0)).save(buffer, format='PNG')
    return buffer.getvalue()


def data_preview(data: bytes, limit: int = 400) -> str:
    text = data.decode('utf-8', errors='replace')
    if len(text) > limit:
        text = text[:limit] + '...'
    return f"{text}\n\n({len(data)} bytes in total)"


def open_folder(path: str):
    folder = path if os.path.isdir(path) else os.path.dirname(path)
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Folder not found: {folder}")
    if sys.platform.startswith('win'):
        os.startfile(folder)
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', folder])
    else:
        subprocess.Popen(['xdg-open', folder])


def reveal_file(path: str):
    path = os.path.normpath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if sys.platform.startswith('win'):
        subprocess.Popen(f'explorer /select,"{path}"')
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', '-R', path])
    else:
        open_folder(os.path.dirname(path))


def open_file(path: str):
    path = os.path.normpath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if sys.platform.startswith('win'):
        os.startfile(path)
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', path])
    else:
        subprocess.Popen(['xdg-open', path])


def run_quick_demo(image_path: str, output_dir: str, message: str = "Hello from the CRT demo", key_size: int = 2048) -> dict:
    public_key, private_key = crypto.generate_key_pair(key_size)
    public_path = os.path.join(output_dir, 'demo_public.pem')
    private_path = os.path.join(output_dir, 'demo_private.pem')
    with open(public_path, 'wb') as file:
        file.write(public_key)
    with open(private_path, 'wb') as file:
        file.write(private_key)

    encrypted = crypto.encrypt_aes(message, public_path, 'aes_text')
    output_path = os.path.join(output_dir, 'demo_encrypted.png')
    stego.encode(encrypted, image_path, output_path)

    hidden = stego.decode(output_path)
    _, decrypted = crypto.decrypt_aes(hidden, private_path)
    decrypted = decrypted.decode('utf-8')
    return {
        'message': message,
        'decrypted': decrypted,
        'matches': decrypted == message,
        'public_path': public_path,
        'private_path': private_path,
        'output_path': output_path,
        'hidden': hidden,
    }


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for b in bases:
        if n == b:
            return True
        if n % b == 0:
            return False
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _fmt(x: int) -> str:
    s = str(x)
    if len(s) <= 40:
        return s
    return f"{s[:18]}...{s[-8:]} ({len(s)} digits)"


def rsa_math(p: int, q: int, e: int, m: int) -> str:
    if not _is_prime(p) or not _is_prime(q):
        raise ValueError("p and q must both be prime numbers")
    if p == q:
        raise ValueError("p and q must be different")
    n = p * q
    phi = (p - 1) * (q - 1)
    if e < 2 or e >= phi or gcd(e, phi) != 1:
        raise ValueError(f"e must be between 2 and phi-1 and coprime with phi = {_fmt(phi)}")
    if m < 0 or m >= n:
        raise ValueError(f"The message number must be from 0 to n-1 (n = {_fmt(n)})")

    d = pow(e, -1, phi)
    c = pow(m, e, n)
    plain = pow(c, d, n)
    dp, dq = d % (p - 1), d % (q - 1)
    qinv = pow(q, -1, p)
    m1, m2 = pow(c, dp, p), pow(c, dq, q)
    h = (qinv * (m1 - m2)) % p
    crt = m2 + h * q

    lines = [
        "STEP 1: Key generation",
        f"p = {_fmt(p)}",
        f"q = {_fmt(q)}",
        f"n = p x q = {_fmt(n)}",
        f"phi = (p-1)(q-1) = {_fmt(phi)}",
        f"e = {_fmt(e)}   (gcd(e, phi) = 1)",
        f"d = e^-1 mod phi = {_fmt(d)}",
        f"Public key  (n, e) = ({_fmt(n)}, {_fmt(e)})",
        f"Private key (n, d) = ({_fmt(n)}, {_fmt(d)})",
        "",
        "STEP 2: Encrypt with the public key",
        f"m = {_fmt(m)}",
        f"c = m^e mod n = {_fmt(c)}",
        "",
        "STEP 3: Decrypt WITHOUT CRT",
        f"m = c^d mod n = {_fmt(plain)}",
        "",
        "STEP 4: Decrypt WITH CRT",
        f"dp = d mod (p-1) = {_fmt(dp)}",
        f"dq = d mod (q-1) = {_fmt(dq)}",
        f"qinv = q^-1 mod p = {_fmt(qinv)}",
        f"m1 = c^dp mod p = {_fmt(m1)}",
        f"m2 = c^dq mod q = {_fmt(m2)}",
        f"h = qinv(m1 - m2) mod p = {_fmt(h)}",
        f"m = m2 + h x q = {_fmt(crt)}",
        "",
        "CHECK",
        f"Original message: {_fmt(m)}",
        f"Without CRT:      {_fmt(plain)}",
        f"With CRT:         {_fmt(crt)}",
        f"Same result: {plain == crt == m}",
        f"m mod p = m1: {crt % p == m1}",
        f"m mod q = m2: {crt % q == m2}",
        "",
        "Note: real RSA (in this app) also adds OAEP padding to the message.",
    ]
    return "\n".join(lines)


def _pixel_difference(original_path: str, changed_path: str) -> tuple:
    with Image.open(original_path) as a, Image.open(changed_path) as b:
        a, b = a.convert('RGB'), b.convert('RGB')
        diff = ImageChops.difference(a, b)
        max_change = max(high for _, high in diff.getextrema())
        changed = sum(1 for px in diff.getdata() if px != (0, 0, 0))
    return changed, max_change


def compare_rsa(image_path: str, output_dir: str, message: str, key_size: int = 2048) -> dict:
    if not message:
        raise ValueError("Type a message first.")
    if len(message.encode('utf-8')) > 190:
        raise ValueError("Message is too long for RSA. Use 190 bytes or fewer.")
    public_key, private_key = crypto.generate_key_pair(key_size)
    public_path = os.path.join(output_dir, 'compare_public.pem')
    private_path = os.path.join(output_dir, 'compare_private.pem')
    with open(public_path, 'wb') as file:
        file.write(public_key)
    with open(private_path, 'wb') as file:
        file.write(private_key)

    plain_path = os.path.join(output_dir, 'compare_no_rsa.png')
    rsa_path = os.path.join(output_dir, 'compare_with_rsa.png')
    stego.encode('plain_text\u2028' + message, image_path, plain_path)
    stego.encode(crypto.encrypt_rsa(message, public_path, 'rsa_text'), image_path, rsa_path)

    hidden_plain = stego.decode(plain_path)
    hidden_rsa = stego.decode(rsa_path)
    _, decrypted = crypto.decrypt_rsa(hidden_rsa, private_path)
    plain_changed, plain_max = _pixel_difference(image_path, plain_path)
    rsa_changed, rsa_max = _pixel_difference(image_path, rsa_path)
    return {
        'message': message,
        'plain_path': plain_path,
        'rsa_path': rsa_path,
        'hidden_plain': hidden_plain,
        'hidden_rsa': hidden_rsa,
        'decrypted': decrypted.decode('utf-8'),
        'plain_changed': plain_changed,
        'plain_max': plain_max,
        'rsa_changed': rsa_changed,
        'rsa_max': rsa_max,
    }

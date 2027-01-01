# Stegosaurus-CRT

A modified version of [Stegosaurus](https://github.com/lemonyte/stegosaurus) that adds the **Chinese Remainder Theorem (CRT)** to an RSA encryption and image steganography system. This is a group project for **Introduction to Cryptography** (University of Antique, CCIS).

## What the system does

- Encrypts and decrypts text and files with **AES** (the AES key is protected with **RSA**) or with **RSA** only.
- Generates RSA public and private key pairs.
- Hides plain or encrypted data inside **PNG images** and extracts it again.

## What we added (CRT modification)

| Tab | What it does |
|---|---|
| **CRT** | A CRT solver (remainders and pairwise coprime moduli) and an RSA-CRT comparison that uses your own private key. It shows `dp`, `dq`, `qinv`, `m1`, `m2`, `h`, checks the result against each congruence, and compares the speed with normal decryption. |
| **RSA Math** | Shows the RSA computation step by step (key generation, encryption, decryption without CRT and with CRT) for numbers you type. |
| **RSA vs No RSA** | Hides the same message in an image with and without RSA, and shows the difference in the hidden data. |
| **Results** | Shows where the encrypted or decrypted file was saved, image previews, **Open in folder**, **Open file**, and a Quick demo. Decrypted text is also saved as `decrypted_text.txt`. |

The CRT code is in `crypto.py` (`crt_solve`, `crt_compare`). The interface is in `gui.py`, and the preview and demo functions are in `helpers.py`. The original AES, RSA, and steganography functions were not changed.

## Requirements

- [Python 3.9](https://www.python.org/downloads/) or higher
- Packages in [`requirements.txt`](requirements.txt): FreeSimpleGUI, PyCryptodome, pillow

## How to run

```
pip install -r requirements.txt
python gui.py
```

1. **Keys** tab: generate an RSA key pair.
2. **Encrypt** tab: choose the method, the output folder, the public key, and a PNG image, then encrypt.
3. **Decrypt** tab: choose `encrypted.png` and the private key, then decrypt.
4. Open the **CRT**, **RSA Math**, **RSA vs No RSA**, or **Results** tab to see the CRT features.

## Group

Group3-Stegosaurus-CRT

- Jeson M. Baliguat (Leader)
- Jovely Espares    (Member)
- Mariel Dalmacio   (Member)
- Faith Maica Rama  (Member)
- Gerolyn Española  (Member)

## Credits and license

Original system: [Stegosaurus](https://github.com/lemonyte/stegosaurus) by Lemonyte, released under the MIT License [`requirements.txt`](requirements.txt)

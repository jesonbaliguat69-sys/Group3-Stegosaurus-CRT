import os
import re
try:
    import FreeSimpleGUI as sg
except ImportError:
    import PySimpleGUI as sg
import crypto
import stego
import helpers

sg.theme('Black')

tab1_layout = [
    [
        sg.Column([
            [sg.Radio("Encrypt with AES encryption", group_id='aes_rsa_radios', key='aes_radio', default=True, enable_events=True)],
            [sg.Radio("Encrypt with RSA encryption", group_id='aes_rsa_radios', key='rsa_radio', default=False, enable_events=True)],
            [sg.Radio("Do not encrypt", group_id='aes_rsa_radios', key='no_encryption_radio', default=False, enable_events=True)],
            [sg.Checkbox("Hide data inside image", key='image_checkbox', default=True, enable_events=True)],

            [sg.Text(text="Output folder", key='output_dir_title')],
            [sg.Column([[sg.Input(key='output_dir'), sg.FolderBrowse(key='output_dir_browse')]], key='output_dir_row')],
            [sg.Text(text='', key='output_dir_message', size=(40, 2))],

            [sg.Text(text="Public key", key='public_key_title')],
            [sg.Column([[sg.Input(key='public_key', disabled_readonly_background_color='black'), sg.FileBrowse(key='public_key_browse', file_types=(('PEM Files', '*.pem'), ))]], key='public_key_row')],
            [sg.Text(text='', key='public_key_message', size=(40, 2))],

            [sg.Text(text="Image file", key='image_file_title')],
            [sg.Column([[sg.Input(key='image_file', disabled_readonly_background_color='black'), sg.FileBrowse(key='image_file_browse', file_types=(('PNG Files', '*.png'), ))]], key='image_file_row')],
            [sg.Text(text='', key='image_file_message', size=(40, 2))]
        ], vertical_alignment='top'),
        sg.VerticalSeparator(),
        sg.Column([
            [
                sg.Radio("Text", 'text_file_radios', key='text_radio', default=True, enable_events=True),
                sg.Radio("File", 'text_file_radios', key='file_radio', default=False, enable_events=True)
            ],
            [sg.Text(text="File", key='file_title')],
            [sg.Column([[sg.Input(key='file', disabled_readonly_background_color='black', disabled=True), sg.FileBrowse(key='file_browse', disabled=True)]], key='file_row')],
            [sg.Text(text='', key='encrypt_file_text', size=(40, 2))],

            [sg.Text(text="Text", key='text_title')],
            [sg.Multiline(default_text='Your message here', size=(40, 15), key='message')],
            [sg.Text(text='', key='encrypt_message_text', size=(40, 2))],
            [sg.Column([[sg.Button(button_text="Encrypt", key='encrypt_button')]])]
        ], vertical_alignment='top')
    ]
]

tab2_layout = [
    [
        sg.Column([
            [sg.Text(text="Encrypted file", key='encrypted_file_title')],
            [sg.Column([[sg.Input(key='encrypted_file'), sg.FileBrowse(key='encrypted_file_browse')]], key='encrypted_file_row')],
            [sg.Text(text='', key='encrypted_file_message', size=(40, 2))],

            [sg.Text(text="Private key", key='private_key_title')],
            [sg.Column([[sg.Input(key='private_key'), sg.FileBrowse(key='private_key_browse', file_types=(('PEM Files', '*.pem'), ))]], key='private_key_row')],
            [sg.Text(text='', key='private_key_message', size=(40, 2))],

            [sg.Text(text="Output folder", key='output_decrypt_dir_title')],
            [sg.Column([[sg.Input(key='output_decrypt_dir', disabled_readonly_background_color='black'), sg.FolderBrowse(key='output_decrypt_dir_browse')]], key='output_decrypt_dir_row')],
            [sg.Text(text='', key='output_decrypt_dir_message', size=(40, 2))]
        ], vertical_alignment='top'),
        sg.VerticalSeparator(),
        sg.Column([
            [sg.Text(text="Text", key='decrypted_message_title')],
            [sg.Multiline(size=(40, 15), disabled=True, key='decrypted_message')],
            [sg.Text(text='', key='decrypt_message', size=(40, 2))],
            [sg.Column([[sg.Button(button_text="Decrypt", key='decrypt_button')]])]
        ], vertical_alignment='top')
    ]
]

tab3_layout = [
    [
        sg.Column([
            [sg.Text("Key size")],
            [sg.Combo(('2048', '3072', '4096', '8192'), default_value='3072', key='key_size')],
            [sg.Text("Output folder")],
            [sg.Column([[sg.Input(key='keys_dir'), sg.FolderBrowse(key='keys_dir_browse')]], key='keys_dir_row')],
            [sg.Text(text='', key='keys_dir_message', size=(40, 2))],
            [sg.Button(button_text="Generate keys", key='generate_button')]
        ], vertical_alignment='top')
    ]
]

tab4_layout = [
    [sg.Text("RSA-CRT comparison", font=('Helvetica', 10, 'bold'))],
    [sg.Text("Private key file (PEM)")],
    [sg.Input(key='crt_key', size=(30, 1)), sg.FileBrowse(key='crt_key_browse', file_types=(('PEM Files', '*.pem'), ))],
    [sg.Button(button_text="Run CRT comparison", key='crt_button')],
    [sg.Text("CRT solver", font=('Helvetica', 10, 'bold'))],
    [sg.Text("Remainders (comma separated)")],
    [sg.Input(key='crt_rem', default_text='2,3,2')],
    [sg.Text("Moduli (comma separated, pairwise coprime)")],
    [sg.Input(key='crt_mod', default_text='3,5,7')],
    [sg.Button(button_text="Solve CRT", key='crt_solve_button')],
    [sg.Multiline(size=(45, 16), disabled=True, key='crt_output')]
]

tab5_layout = [
    [sg.Text("Last result", font=('Helvetica', 10, 'bold'))],
    [sg.Text('Nothing yet. Run Encrypt or Decrypt first.', key='res_path', size=(70, 3))],
    [sg.Button("Open in folder", key='open_folder_button'), sg.Button("Open file", key='open_file_button'), sg.Button("Quick demo (Encrypt and Decrypt)", key='demo_button')],
    [
        sg.Column([[sg.Text("Original image")], [sg.Image(key='img_orig', size=(170, 170))]]),
        sg.Column([[sg.Text("Encrypted image")], [sg.Image(key='img_enc', size=(170, 170))]]),
        sg.Column([[sg.Text("Decrypted image")], [sg.Image(key='img_dec', size=(170, 170))]])
    ],
    [sg.Text("Encrypted data preview")],
    [sg.Multiline(size=(70, 5), disabled=True, key='enc_preview')],
    [sg.Text("Decrypted result")],
    [sg.Multiline(size=(70, 5), disabled=True, key='dec_preview')]
]

tab6_layout = [
    [sg.Text("RSA computation step by step", font=('Helvetica', 10, 'bold'))],
    [
        sg.Text("p"), sg.Input(key='math_p', default_text='61', size=(8, 1)),
        sg.Text("q"), sg.Input(key='math_q', default_text='53', size=(8, 1)),
        sg.Text("e"), sg.Input(key='math_e', default_text='17', size=(8, 1)),
        sg.Text("Message (number)"), sg.Input(key='math_m', default_text='65', size=(10, 1))
    ],
    [sg.Button(button_text="Show RSA computation", key='rsa_math_button')],
    [sg.Multiline(size=(80, 24), disabled=True, key='rsa_math_output')]
]

tab7_layout = [
    [sg.Text("Hide a message in an image: with RSA and without RSA", font=('Helvetica', 10, 'bold'))],
    [sg.Text("Message"), sg.Input(key='cmp_message', default_text='Hello CRT', size=(40, 1))],
    [sg.Text("Uses the Output folder and Image file (PNG) from the Encrypt tab.")],
    [sg.Button(button_text="Compare with RSA and without RSA", key='cmp_button')],
    [
        sg.Column([[sg.Text("Original image")], [sg.Image(key='img_cmp_orig', size=(170, 170))]]),
        sg.Column([[sg.Text("Hidden WITHOUT RSA")], [sg.Image(key='img_cmp_plain', size=(170, 170))]]),
        sg.Column([[sg.Text("Hidden WITH RSA")], [sg.Image(key='img_cmp_rsa', size=(170, 170))]])
    ],
    [sg.Multiline(size=(80, 12), disabled=True, key='cmp_output')]
]

layout = [
    [
        sg.TabGroup([
            [sg.Tab("Encrypt", tab1_layout), sg.Tab("Decrypt", tab2_layout), sg.Tab("Results", tab5_layout, key='tab_results'), sg.Tab("RSA Math", tab6_layout), sg.Tab("RSA vs No RSA", tab7_layout), sg.Tab("Keys", tab3_layout), sg.Tab("CRT", tab4_layout)]
        ], key='tabs')
    ]
]


last_saved_path = ''


def save_file(path: str, data: bytes):
    global last_saved_path
    try:
        with open(path, 'xb') as file:
            file.write(data)
        last_saved_path = path
    except FileExistsError:
        filename, extension = os.path.splitext(path)
        path = filename + '{}' + extension
        counter = 1
        while os.path.isfile(path.format(counter)):
            counter += 1
        path = path.format(counter)
        path = save_file(path, data)
    return path


state = {'folder': '', 'file': ''}
window = sg.Window("Stegosaurus", layout)


def show_image(key: str, path: str = None):
    try:
        data = helpers.thumbnail_bytes(path) if path else helpers.blank_png()
    except Exception:
        data = helpers.blank_png()
    window[key].update(data=data)


def preview_encrypted(path: str):
    try:
        if path.lower().endswith('.png'):
            raw = stego.decode(path)
        else:
            with open(path, 'rb') as file:
                raw = file.read()
        window['enc_preview'].update(helpers.data_preview(raw))
    except Exception as exception:
        window['enc_preview'].update(f"Cannot preview: {exception}")


def select_results_tab():
    try:
        window['tab_results'].select()
    except Exception:
        pass


def show_encrypt_result(values):
    uses_image = values['image_checkbox'] or values['no_encryption_radio']
    path = f"{values['output_dir']}/encrypted.png" if uses_image else last_saved_path
    path = os.path.normpath(path)
    state['folder'] = os.path.dirname(path)
    state['file'] = path
    window['res_path'].update(f"Encrypted data saved to:\n{path}")
    show_image('img_orig', values['image_file'] if uses_image else None)
    show_image('img_enc', path if uses_image else None)
    show_image('img_dec', None)
    preview_encrypted(path)
    window['dec_preview'].update('')
    select_results_tab()


def show_decrypt_result(values):
    text = window['decrypted_message'].get()
    encrypted_file = os.path.normpath(values['encrypted_file'])
    is_png = encrypted_file.lower().endswith('.png')
    match = re.search(r"Saved decrypted data to file '(.+?)'", text)
    if match:
        saved = os.path.normpath(match.group(1))
        state['folder'] = os.path.dirname(saved)
        state['file'] = saved
        window['res_path'].update(f"Decrypted file saved to:\n{saved}")
        show_image('img_dec', saved if saved.lower().endswith(helpers.IMAGE_EXTENSIONS) else None)
    else:
        folder = values['output_decrypt_dir'] if os.path.isdir(values['output_decrypt_dir']) else os.path.dirname(encrypted_file)
        try:
            saved = os.path.normpath(save_file(f"{folder}/decrypted_text.txt", text.encode('utf-8')))
            state['folder'] = os.path.dirname(saved)
            state['file'] = saved
            window['res_path'].update(f"Decrypted text saved to:\n{saved}")
        except Exception as exception:
            state['folder'] = os.path.dirname(encrypted_file)
            state['file'] = encrypted_file
            window['res_path'].update(f"Decrypted text is shown below, but it could not be saved as a file.\n{exception}")
        show_image('img_dec', None)
    show_image('img_orig', None)
    show_image('img_enc', encrypted_file if is_png else None)
    preview_encrypted(encrypted_file)
    window['dec_preview'].update(text)
    select_results_tab()


def after_event(event, values):
    if event == 'encrypt_button' and window['encrypt_message_text'].get().startswith('Successfully'):
        show_encrypt_result(values)
    elif event == 'decrypt_button' and window['decrypt_message'].get().startswith('Successfully'):
        show_decrypt_result(values)


while True:
    window.refresh()
    event, values = window.read()
    if event == 'encrypt_button':
        window['encrypt_message_text'].update('')
    elif event == 'decrypt_button':
        window['decrypt_message'].update('')
    if event == sg.WIN_CLOSED:
        break

    elif event == 'rsa_math_button':
        try:
            window['rsa_math_output'].update(helpers.rsa_math(
                int(values['math_p']), int(values['math_q']), int(values['math_e']), int(values['math_m'])))
        except Exception as exception:
            window['rsa_math_output'].update(f"Error: {exception}")

    elif event == 'cmp_button':
        if not os.path.isdir(values['output_dir']) or not os.path.isfile(values['image_file']):
            window['cmp_output'].update("First choose an Output folder and a PNG Image file in the Encrypt tab.")
        else:
            window['cmp_output'].update("Working (making a key, hiding the message twice)... please wait")
            window.refresh()
            try:
                r = helpers.compare_rsa(values['image_file'], values['output_dir'], values['cmp_message'])
                show_image('img_cmp_orig', values['image_file'])
                show_image('img_cmp_plain', r['plain_path'])
                show_image('img_cmp_rsa', r['rsa_path'])
                state['folder'] = os.path.dirname(os.path.normpath(r['rsa_path']))
                state['file'] = os.path.normpath(r['rsa_path'])
                window['cmp_output'].update(
                    f"Message: {r['message']}\n\n"
                    "WITHOUT RSA (anyone can extract and read this):\n"
                    f"{r['hidden_plain'].decode('utf-8', errors='replace')}\n\n"
                    "WITH RSA (extracted data, unreadable without the private key):\n"
                    f"{r['hidden_rsa'].decode('utf-8', errors='replace')[:200]}...\n\n"
                    f"Decrypted with the private key: {r['decrypted']}\n\n"
                    f"Pixels changed: {r['plain_changed']} (no RSA), {r['rsa_changed']} (with RSA)\n"
                    f"Biggest change in any color value: {r['plain_max']} (no RSA), {r['rsa_max']} (with RSA) out of 255\n"
                    f"Saved in: {os.path.normpath(state['folder'])}"
                )
            except Exception as exception:
                window['cmp_output'].update(f"Failed\n{exception}")

    elif event == 'open_folder_button':
        if not state['file'] and not state['folder']:
            window['res_path'].update("Nothing to open yet. Run Encrypt or Decrypt first.")
        else:
            try:
                if state['file']:
                    helpers.reveal_file(state['file'])
                else:
                    helpers.open_folder(state['folder'])
            except Exception as exception:
                window['res_path'].update(f"Cannot open folder\n{exception}")

    elif event == 'open_file_button':
        if not state['file']:
            window['res_path'].update("Nothing to open yet. Run Encrypt or Decrypt first.")
        else:
            try:
                helpers.open_file(state['file'])
            except Exception as exception:
                window['res_path'].update(f"Cannot open file\n{exception}")

    elif event == 'demo_button':
        if not os.path.isdir(values['output_dir']) or not os.path.isfile(values['image_file']):
            window['res_path'].update("For the demo, first choose an Output folder and a PNG Image file in the Encrypt tab.")
        else:
            window['res_path'].update("Running demo (making a key, encrypting, decrypting). Please wait...")
            window.refresh()
            try:
                r = helpers.run_quick_demo(values['image_file'], values['output_dir'])
                saved = os.path.normpath(r['output_path'])
                state['folder'] = os.path.dirname(saved)
                state['file'] = saved
                window['res_path'].update(f"Demo finished. Encrypted image saved to:\n{saved}\n(demo_public.pem and demo_private.pem are in the same folder)")
                show_image('img_orig', values['image_file'])
                show_image('img_enc', r['output_path'])
                show_image('img_dec', None)
                window['enc_preview'].update(helpers.data_preview(r['hidden']))
                window['dec_preview'].update(
                    f"Original message:  {r['message']}\n"
                    f"Decrypted message: {r['decrypted']}\n"
                    f"Match: {r['matches']}\n\n"
                    "The AES key was unlocked with the RSA private key. See the CRT tab for how CRT speeds up RSA decryption."
                )
                select_results_tab()
            except Exception as exception:
                window['res_path'].update(f"Demo failed\n{exception}")

    elif event == 'generate_button':
        if not os.path.exists(values['keys_dir']):
            window['keys_dir_message'].update("Invalid folder", text_color='red')
        else:
            try:
                public_key, private_key = crypto.generate_key_pair(int(values['key_size']))
                save_file(f"{values['keys_dir']}/public_{values['key_size']}.pem", public_key)
                save_file(f"{values['keys_dir']}/private_{values['key_size']}.pem", private_key)
                window['keys_dir_message'].update("Successfully generated key pair", text_color='green')
            except Exception as exception:
                window['keys_dir_message'].update(f"Unable to generate key pair\n{exception}", text_color='red')

    elif event == 'crt_button':
        if not os.path.exists(values['crt_key']):
            window['crt_output'].update("Invalid PEM file")
        else:
            try:
                r = crypto.crt_compare(values['crt_key'])
                speedup = r['t_normal'] / r['t_crt']
                window['crt_output'].update(
                    f"Key size: {r['bits']} bits\n\n"
                    f"dp = {str(r['dp'])[:30]}...\n"
                    f"dq = {str(r['dq'])[:30]}...\n"
                    f"qinv = {str(r['qinv'])[:30]}...\n\n"
                    f"m1 = c^dp mod p = {str(r['m1'])[:30]}...\n"
                    f"m2 = c^dq mod q = {str(r['m2'])[:30]}...\n"
                    f"h = qinv(m1 - m2) mod p = {str(r['h'])[:30]}...\n\n"
                    f"Without CRT: {str(r['plain'])[:30]}...\n"
                    f"With CRT:    {str(r['crt'])[:30]}...\n"
                    f"Same result: {r['plain'] == r['crt']}\n"
                    f"m mod p = m1: {r['check_p']}\n"
                    f"m mod q = m2: {r['check_q']}\n\n"
                    f"{r['iterations']} runs without CRT: {r['t_normal']:.4f}s\n"
                    f"{r['iterations']} runs with CRT:    {r['t_crt']:.4f}s\n"
                    f"Speedup: {speedup:.2f}x"
                )
            except Exception as exception:
                window['crt_output'].update(f"Unable to read key\n{exception}")

    elif event == 'crt_solve_button':
        try:
            remainders = [int(v) for v in values['crt_rem'].split(',')]
            moduli = [int(v) for v in values['crt_mod'].split(',')]
            r = crypto.crt_solve(remainders, moduli)
            lines = [f"M = product of moduli = {r['M']}", ""]
            for rem, mod, mi, yi in r['steps']:
                lines.append(f"x = {rem} (mod {mod}): Mi = {mi}, yi = {yi}")
            lines.append("")
            lines.append(f"x = {r['x']}")
            lines.append("")
            for rem, mod, ok in zip(remainders, moduli, r['checks']):
                lines.append(f"{r['x']} mod {mod} = {r['x'] % mod} (expected {rem % mod}): {ok}")
            window['crt_output'].update("\n".join(lines))
        except Exception as exception:
            window['crt_output'].update(f"Error: {exception}")

    elif event == 'encrypt_button':
        if not os.path.exists(values['output_dir']):
            window['output_dir_message'].update("Invalid folder", text_color='red')
        if values['no_encryption_radio'] is False:
            if not os.path.exists(values['public_key']):
                window['public_key_message'].update("Invalid PEM file", text_color='red')
        if values['image_checkbox']:
            if not os.path.exists(values['image_file']):
                window['image_file_message'].update("Invalid PNG file", text_color='red')
        try:
            if values['rsa_radio']:
                if not values['image_checkbox']:
                    if os.path.exists(values['output_dir']) and os.path.exists(values['public_key']):
                        window['output_dir_message'].update('')
                        window['public_key_message'].update('')

                        if values['text_radio']:
                            output_path = f"{values['output_dir']}/encrypted"
                            encrypted = crypto.encrypt_rsa(values['message'], values['public_key'], 'rsa_text')
                            save_file(output_path, encrypted)
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                        elif values['file_radio']:
                            with open(values['file'], 'rb') as input_file:
                                file_data = input_file.read()
                            output_path = f"{values['output_dir']}/{os.path.basename(values['file'])}.encrypted"
                            encrypted = crypto.encrypt_rsa(file_data, values['public_key'], f"rsa_file:{os.path.basename(values['file'])}")
                            save_file(output_path, encrypted)
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                elif values['image_checkbox']:
                    if os.path.exists(values['output_dir']) and os.path.exists(values['public_key']) and os.path.exists(values['image_file']):
                        window['output_dir_message'].update('')
                        window['public_key_message'].update('')
                        window['image_file_message'].update('')

                        if values['text_radio']:
                            encrypted = crypto.encrypt_rsa(values['message'], values['public_key'], 'rsa_text')
                            stego.encode(encrypted, values['image_file'], f"{values['output_dir']}/encrypted.png")
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                        elif values['file_radio']:
                            with open(values['file'], 'rb') as input_file:
                                file_data = input_file.read()
                            encrypted = crypto.encrypt_rsa(file_data, values['public_key'], f"rsa_file:{os.path.basename(values['file'])}")
                            stego.encode(encrypted, values['image_file'], f"{values['output_dir']}/encrypted.png")
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

            elif values['aes_radio']:
                if not values['image_checkbox']:
                    if os.path.exists(values['output_dir']) and os.path.exists(values['public_key']):
                        window['output_dir_message'].update('')
                        window['public_key_message'].update('')

                        if values['text_radio']:
                            output_path = f"{values['output_dir']}/encrypted"
                            encrypted = crypto.encrypt_aes(values['message'], values['public_key'], 'aes_text')
                            save_file(output_path, encrypted)
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                        elif values['file_radio']:
                            with open(values['file'], 'rb') as input_file:
                                file_data = input_file.read()
                            output_path = f"{values['output_dir']}/{os.path.basename(values['file'])}.encrypted"
                            encrypted = crypto.encrypt_aes(file_data, values['public_key'], f"aes_file:{os.path.basename(values['file'])}")
                            save_file(output_path, encrypted)
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                elif values['image_checkbox']:
                    if os.path.exists(values['output_dir']) and os.path.exists(values['public_key']) and os.path.exists(values['image_file']):
                        window['output_dir_message'].update('')
                        window['public_key_message'].update('')
                        window['image_file_message'].update('')

                        if values['text_radio']:
                            encrypted = crypto.encrypt_aes(values['message'], values['public_key'], 'aes_text')
                            stego.encode(encrypted, values['image_file'], f"{values['output_dir']}/encrypted.png")
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                        elif values['file_radio']:
                            with open(values['file'], 'rb') as input_file:
                                file_data = input_file.read()
                            encrypted = crypto.encrypt_aes(file_data, values['public_key'], f"aes_file:{os.path.basename(values['file'])}")
                            stego.encode(encrypted, values['image_file'], f"{values['output_dir']}/encrypted.png")
                            window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

            elif values['no_encryption_radio'] and values['image_checkbox']:
                if os.path.exists(values['output_dir']) and os.path.exists(values['image_file']):
                    window['output_dir_message'].update('')
                    window['image_file_message'].update('')

                    if values['text_radio']:
                        stego.encode('plain_text\u2028' + values['message'], values['image_file'], f"{values['output_dir']}/encrypted.png")
                        window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

                    elif values['file_radio']:
                        with open(values['file'], 'rb') as input_file:
                            file_data = input_file.read()
                        stego.encode(f"plain_file:{os.path.basename(values['file'])}\u2028".encode('utf-8') + file_data, values['image_file'], f"{values['output_dir']}/encrypted.png")
                        window['encrypt_message_text'].update("Successfully encrypted", text_color='green')

        except Exception as exception:
            window['encrypt_message_text'].update(f"Unable to encrypt\n{exception}", text_color='red')

    elif event == 'decrypt_button':
        if not os.path.exists(values['encrypted_file']):
            window['encrypted_file_message'].update("Invalid file", text_color='red')
        try:
            with open(values['encrypted_file'], 'rb') as input_file:
                encrypted = input_file.read()

            if values['encrypted_file'].split('.')[-1].lower() == 'png':
                encrypted = stego.decode(values['encrypted_file'])
                sep = '\u2028'.encode('utf-8')

                if encrypted.split(sep)[0] == b'plain_text':
                    window['decrypted_message'].update(encrypted.split(sep)[1].decode('utf-8'))
                    window['decrypt_message'].update('Successfully decrypted file', text_color='green')
                    after_event(event, values)
                    continue

                elif encrypted.split(sep)[0].startswith(b'plain_file:'):
                    filename = encrypted.split(sep)[0].split(b':')[1].decode('utf-8')
                    decrypted = encrypted.split(sep)[1]
                    filename = save_file(f"{values['output_decrypt_dir']}/{filename}", decrypted)
                    try:
                        window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'. Contents:\n\n{decrypted.decode('utf-8')}")
                    except Exception:
                        window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'.")
                    window['decrypt_message'].update("Successfully decrypted file", text_color='green')
                    after_event(event, values)
                    continue

            header = crypto.get_header(encrypted)

            if header == b'rsa_text':
                header, decrypted = crypto.decrypt_rsa(encrypted, values['private_key'])
                window['decrypted_message'].update(decrypted.decode('utf-8'))
                window['decrypt_message'].update("Successfully decrypted file", text_color='green')

            elif header == b'aes_text':
                header, decrypted = crypto.decrypt_aes(encrypted, values['private_key'])
                window['decrypted_message'].update(decrypted.decode('utf-8'))
                window['decrypt_message'].update("Successfully decrypted file", text_color='green')

            elif not os.path.exists(values['output_decrypt_dir']):
                window['output_decrypt_dir_message'].update("Invalid folder", text_color='red')

            elif header.startswith(b'rsa_file:'):
                filename = header.split(b':')[1].decode('utf-8')
                header, decrypted = crypto.decrypt_rsa(encrypted, values['private_key'])
                filename = save_file(f"{values['output_decrypt_dir']}/{filename}", decrypted)
                try:
                    window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'. Contents:\n\n{decrypted.decode('utf-8')}")
                except Exception:
                    window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'.")
                window['decrypt_message'].update("Successfully decrypted file", text_color='green')

            elif header.startswith(b'aes_file:'):
                filename = header.split(b':')[1].decode('utf-8')
                header, decrypted = crypto.decrypt_aes(encrypted, values['private_key'])
                filename = save_file(f"{values['output_decrypt_dir']}/{filename}", decrypted)
                try:
                    window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'. Contents:\n\n{decrypted.decode('utf-8')}")
                except Exception:
                    window['decrypted_message'].update(f"Saved decrypted data to file '{filename}'.")
                window['decrypt_message'].update("Successfully decrypted file", text_color='green')

            else:
                window['decrypted_message'].update('')
                window['decrypt_message'].update("Unable to decrypt file\nUnknown file", text_color='red')

        except Exception as exception:
            window['decrypted_message'].update('')
            window['decrypt_message'].update(f"Unable to decrypt file\n{exception}", text_color='red')

    after_event(event, values)

    if values['text_radio']:
        window['message'].update(disabled=False)
        window['message'].Widget.config(bg='#4D4D4D')
        window['file'].update(disabled=True)
        window['file_browse'].update(disabled=True)

    elif values['file_radio']:
        window['message'].update(disabled=True)
        window['message'].Widget.config(bg='#000000')
        window['file'].update(disabled=False)
        window['file_browse'].update(disabled=False)

    if values['no_encryption_radio']:
        window['image_checkbox'].update(True, disabled=True)
        window['image_file'].update(disabled=False)
        window['image_file_browse'].update(disabled=False)
        window['public_key'].update(disabled=True)
        window['public_key_browse'].update(disabled=True)

    elif not values['no_encryption_radio']:
        window['image_checkbox'].update(disabled=False)
        window['image_file'].update(disabled=False)
        window['image_file_browse'].update(disabled=False)
        window['public_key'].update(disabled=False)
        window['public_key_browse'].update(disabled=False)

    if values['image_checkbox']:
        window['image_file'].update(disabled=False)
        window['image_file_browse'].update(disabled=False)

    elif not values['image_checkbox'] and not values['no_encryption_radio']:
        window['image_file'].update(disabled=True)
        window['image_file_browse'].update(disabled=True)

window.close()

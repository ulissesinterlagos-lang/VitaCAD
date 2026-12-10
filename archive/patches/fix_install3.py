with open('model/certificacao.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The file ends with '}', replace the last } with } + install function
new_content = content[:-1] + '\n\ndef install(win):\n    """Instala o comando CERTIFICACAO no gerenciador de comandos."""\n    try:\n        from core.command_manager import ALIASES\n        if "CERTIFICACAO" not in ALIASES:\n            ALIASES["CERTIFICACAO"] = "CERTIFICACAO"\n            ALIASES["CERT"] = "CERTIFICACAO"\n    except Exception:\n        pass\n}'

with open('model/certificacao.py', 'w', encoding='utf-8') as f:
    f.write(new_content)
print('Done')
with open('model/certificacao.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The file ends with '}', replace the last } with } + install function
new_content = content[:-1] + '''

def install(win):
    """Instala o comando CERTIFICACAO no gerenciador de comandos."""
    try:
        from core.command_manager import ALIASES
        if "CERTIFICACAO" not in ALIASES:
            ALIASES["CERTIFICACAO"] = "CERTIFICACAO"
            ALIASES["CERT"] = "CERTIFICACAO"
    except Exception:
        pass
}'''

with open('model/certificacao.py', 'w', encoding='utf-8') as f:
    f.write(new_content)
print('Done')
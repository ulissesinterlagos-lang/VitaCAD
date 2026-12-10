with open('model/certificacao.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the last } with } + install function
new_content = content.replace(
    '}',
    '}\n\ndef install(win):\n    """Instala o comando CERTIFICACAO no gerenciador de comandos."""\n    try:\n        from core.command_manager import ALIASES\n        if "CERTIFICACAO" not in ALIASES:\n            ALIASES["CERTIFICACAO"] = "CERTIFICACAO"\n            ALIASES["CERT"] = "CERTIFICACAO"\n    except Exception:\n        pass\n',
    1  # Replace only the last occurrence
)

with open('model/certificacao.py', 'w', encoding='utf-8') as f:
    f.write(new_content)
print('Done')
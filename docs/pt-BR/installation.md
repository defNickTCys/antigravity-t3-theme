[English](../installation.md) | Português (BR)

# Instalação, CLI e tipografia

[← README](../../README.pt-BR.md)

## Importar no T3 Code

No aplicativo desktop ou na Web, inclusive em [app.t3.codes](https://app.t3.codes), baixe o [Antigravity](../../dist/antigravity.t3-theme.json) ou o [Antigravity High Contrast](../../dist/antigravity-high-contrast.t3-theme.json). Abra **Configurações → Aparência → Adicionar tema → Escolher arquivos** e selecione o arquivo. **Criar tema → Importar** é outra forma de importação. O ThemeFile inclui todos os 61 papéis de cor por aparência, CSS e realce de `syntax`.

## Instalar um tema de ambiente pela CLI

O comando `t3 theme set <arquivo.json>` publica e ativa o tema de ambiente em um único passo atômico (com lock e rollback nativos). A cópia para o ambiente omite `syntax`, conforme o [formato de temas de ambiente do T3 Code](https://github.com/pingdotgg/t3code/blob/main/docs/user/appearance.md#environment-themes). Substitua `antigravity` por `antigravity-high-contrast` para usar a variante High Contrast.

**Windows (PowerShell 7):**

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json" -OutFile "antigravity.json"
t3 theme set .\antigravity.json
```

**macOS / Linux (Bash):**

```bash
curl -fsSLO https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json
t3 theme set ./antigravity.json
```

Para consultar ou limpar o padrão do ambiente depois, use `t3 theme show` ou `t3 theme clear`.

## Publicar a partir de uma cópia local

Com Python 3.10 ou superior, o publicador valida e instala atomicamente o tema de ambiente:

```bash
python -I -X utf8 scripts/publish_local.py --theme antigravity
python -I -X utf8 scripts/publish_local.py --theme antigravity-high-contrast
```

Use `--dry-run` para validar e mostrar o destino ou `--set` para também ativar o tema ao publicar no diretório padrão. Consulte [Como contribuir](../../CONTRIBUTING.md) para os comandos de build e validação.

## Atalhos e recuperação

- Abrir o seletor de temas: `Ctrl+Alt+A` no Windows/Linux ou `Cmd+Option+A` no macOS.
- Alternar entre Sistema / Claro / Escuro: `Ctrl+Alt+Shift+A` ou `Cmd+Option+Shift+A` no macOS.
- Restaurar o padrão pelo terminal: `t3 theme set t3-chat`.

## Tipografia opcional

O tema não substitui globalmente as fontes configuradas. Para uma aparência mais próxima do Antigravity, você pode instalar Google Sans Flex e Google Sans Code com os scripts, que baixam as fontes de um commit fixado do Google Fonts e verificam seus hashes SHA-256:

```powershell
pwsh -File scripts/install_fonts.ps1
```

```bash
bash scripts/install_fonts.sh
```

Em **Configurações → Aparência → Tipografia**, defina **Interface / Compositor** como `Google Sans Flex` e **Código** como `Google Sans Code`; mantenha a fonte de terminal de sua preferência. Reinicie o T3 Code se as fontes não aparecerem. As fontes são opcionais e não estão incluídas no pacote; consulte os [avisos de terceiros](../../THIRD_PARTY_NOTICES.md).

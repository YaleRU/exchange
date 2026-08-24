# Чистые PDF-шаблоны документов

Готовые к печати бланки по фотографиям заполненных документов.
Рукописный текст убран; печатный текст и структура сохранены.

## Файлы

| Файл | Содержание |
|------|------------|
| `blank-templates-all.pdf` | Все 4 бланка в одном PDF |
| `01-protokol-oprosa.pdf` | Протокол опроса |
| `02-dogovor-dbo-rosbank.pdf` | Фрагмент договора ДБО (Росбанк) |
| `03-soglashenie-osmotr.pdf` | Соглашение на осмотр (стр. 2) |
| `04-mesto-hraneniya-kluchey.pdf` | Место хранения ключей / средства связи |

## Пересборка

```bash
pip install reportlab pypdf pymupdf
python3 documents/generate_templates.py
```

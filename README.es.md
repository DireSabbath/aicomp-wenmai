> [English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [日本語](README.ja.md) | [Português](README.pt.md) | [한국어](README.ko.md) | [العربية](README.ar.md) | [Русский](README.ru.md) | [Italiano](README.it.md)

# Wenmai: una lectura en seis dimensiones de los danmaku en vídeos populares de cultura tradicional

Trabajo «IA + código abierto» de AIC 2026. Los vídeos populares de cultura tradicional acumulan tantos danmaku que nadie puede codificarlos a mano según seis dimensiones y diecisiete categorías. Este repositorio convierte el libro de códigos en un proceso recalculable: las reglas se ocupan de la codificación interpretable, un modelo de caracteres cubre los enunciados que las reglas todavía no alcanzan, y una página sin conexión dibuja las agrupaciones por tiempo, símbolo y soporte.

El material del concurso, el plan y la simulación están en [`plan/`](plan/) (antiguo repositorio `aicomp-wenmai-plan`, ya fusionado aquí).

```bash
python -m wenmai eval
python -m unittest wenmai.test_wenmai
python danmaku/test_crawl.py
```

Para el rastreo completo, las figuras y el ajuste fino en GPU véase [wenmai/README.md](wenmai/README.md). El informe técnico está en [wenmai/技术报告.md](wenmai/技术报告.md). Cómo leer el enunciado del concurso, a qué criterio de puntuación responde el trabajo y la lista completa del análisis de danmaku están en [wenmai/赛题解读与分析清单.md](wenmai/赛题解读与分析清单.md). Las reglas de muestreo están en [danmaku/SCOPE.md](danmaku/SCOPE.md).

El texto de los danmaku no entra en git. `reception/` es un piloto anterior de opinión pública y ya no define el muestreo.

## Material del concurso

De [aicomp.cn](https://www.aicomp.cn/) se conserva «IA + código abierto» del concurso de algoritmos, junto con el reglamento, la inscripción y el material de difusión comunes a todo el certamen.

## Alcance conservado

| Alcance | Páginas | Notas |
| --- | ---: | --- |
| IA + código abierto | 2 | Reglas del concurso, más aviso, reglamento y esquema del informe técnico |
| Material general | 9 | Panorama del certamen, reglamento, aviso de la octava edición, inscripción, transferencia corporativa, registro de profesores, contactos regionales, material de difusión |

## Estructura

- `wenmai/`: libro de códigos, análisis, visualización e informes
- `danmaku/`: scripts de rastreo y lista de vídeos populares
- `data/catalog.json`: índice de páginas, contactos, URL de adjuntos
- `data/markdown/`: texto del enunciado
- `data/raw/`: JSON sin procesar

Los contactos de los comités organizadores regionales son imágenes en el sitio oficial; localmente son:

- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_01.png`
- `data/attachments/_files/2026年省级市级选拔赛赛区联系方式_00-1.png`

Volver a ejecutar `python scrape.py` rastrea de nuevo todas las pistas. Este catálogo solo debería conservar el alcance anterior.

---
name: adr
description: Registra una decisión de arquitectura (ADR) en docs/adr/ con contexto, opciones consideradas y consecuencias. Úsala cuando se elige una tecnología, patrón o dependencia estructural.
---

# Registrar un ADR

1. Copia `docs/adr/0000-template.md` a `docs/adr/NNNN-titulo-corto.md` con el siguiente número libre.
2. Completa: contexto (el problema, no la solución), opciones consideradas (mínimo dos, con pros y contras),
   decisión, consecuencias (positivas y negativas) y cómo se revisará.
3. Estado inicial: `Propuesto`. Solo un humano lo cambia a `Aceptado`.
4. Si el ADR reemplaza otro, enlázalos en ambos sentidos.
5. Si alguna afirmación sobre una herramienta o librería no está verificada, márcala con `⚠ verificar`.

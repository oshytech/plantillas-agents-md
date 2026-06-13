<!--
Plantilla de AGENTS.md anidado para la carpeta de frontend de un repositorio que también
tiene backend. OshyTech, https://oshy.tech

Cópiala a la carpeta del frontend, por ejemplo web/AGENTS.md. Contiene solo lo que vale
dentro de esa carpeta: no repitas nada del AGENTS.md de la raíz. Si el repositorio es
solo un frontend, usa la plantilla de stack de React, Next.js o Astro en la raíz.
Para que Claude Code la cargue al trabajar ahí, pon a su lado un CLAUDE.md cuya única
línea sea la importación `@AGENTS.md`.

Sustituye cada marcador con la forma <descripcion-en-minusculas>, borra lo que no
aplique y borra este comentario.
-->
# Frontend

Reglas para el código de interfaz de esta carpeta. Se suman a las del `AGENTS.md` de la raíz.

## Comandos

Se lanzan desde esta carpeta.

```bash
<comando-para-arrancar-el-frontend>          # queda en <url-local-del-frontend>
<comando-para-los-tests-del-frontend>
<comando-para-un-solo-fichero-de-test>
<comando-de-lint-y-tipos>
<comando-de-build>
```

## Estructura

- `<carpeta-de-pantallas>`: una carpeta por pantalla o ruta.
- `<carpeta-de-componentes-compartidos>`: componentes sin lógica de negocio. Mira aquí antes de crear uno.
- `<carpeta-del-cliente-de-api>`: la única puerta hacia el backend.
- `<carpeta-de-variables-de-diseno>`: colores, espaciados y tipografías.

## Convenciones

- Las llamadas al backend pasan por `<carpeta-del-cliente-de-api>`. Un componente no construye URL ni llama a la red por su cuenta.
- Los tipos de la API salen de <origen-de-los-tipos-de-la-api>. No los copies a mano.
- Colores, espaciados y tamaños salen de las variables de diseño. Sin valores sueltos en los componentes.
- Estilos con <solucion-de-estilos>. No añadas otra.
- Elementos semánticos: `button` para una acción y un enlace para navegar. Cada campo tiene su `label` y cada imagen su `alt`.
- Toda la interfaz se puede usar con teclado y el foco se ve.
- Los textos visibles van en <fichero-o-sistema-de-textos>, no escritos en el componente.
- Toda vista que carga datos resuelve cuatro estados: cargando, error, vacío y con datos.
- <regla-sobre-donde-vive-el-estado>

## Cómo se comprueba

- Tests de componente que buscan por rol o por texto visible, no por clase CSS.
- Tras un cambio visual, abre la pantalla en el navegador en ancho de móvil y de escritorio, y recórrela con el teclado.
- Si el cambio toca un flujo cubierto por tests de extremo a extremo, lánzalos con <comando-de-tests-de-extremo-a-extremo>.

## Límites

- No cambies el contrato con el backend desde aquí. Si hace falta un campo nuevo, dilo.
- No añadas dependencias de interfaz (componentes, iconos, gráficos, fechas) sin preguntar. Di cuánto pesan en el build.
- No toques `<carpeta-de-codigo-generado>`: se regenera.
- No dejes claves ni secretos en el código de cliente. Todo lo que llega al navegador es público.

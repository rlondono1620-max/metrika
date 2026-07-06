# Metrika — Historias de usuario

## Roles (propuesta, a validar con el cliente)

| Rol | Quién es | Acceso |
|---|---|---|
| **Admin / Producción** | Equipo de producción del reality, líder del proyecto | Total: crea campañas, talentos, presupuestos, usuarios, configura EMV |
| **Analista / Community** | Equipo de social/agencia que opera el día a día | Crea/edita contenido dentro de campañas activas, etiqueta posts, revisa alertas. No borra campañas ni gestiona usuarios |
| **Cliente / Stakeholder** | Marca patrocinadora, canal, gerencia | Solo lectura: dashboards, reportes, exportables. No edita nada |

---

## Admin / Producción

1. Como Admin, quiero crear una campaña con nombre, fechas de inicio/fin y presupuesto de inversión, para delimitar qué contenido se trackea y comparar contra esa inversión.
2. Como Admin, quiero agregar talentos a una campaña por @usuario o URL de perfil (IG/TikTok), y que el sistema valide que la cuenta es pública y traiga el número de seguidores automáticamente, para no tener que digitar esos datos a mano.
3. Como Admin, quiero que el sistema clasifique automáticamente a cada talento en un tier (VIP, Mega/Top, Macro, Mid-Tier, Micro, Nano) según su número de seguidores, para poder comparar peras con peras.
4. Como Admin, quiero definir hashtags oficiales de campaña, para medir la conversación generada específicamente por esa campaña además del contenido de los talentos.
5. Como Admin, quiero configurar las tarifas de EMV (valor estimado por like, comentario, share, view, por plataforma), para que el sistema calcule el valor de medios de cada publicación.
6. Como Admin, quiero ver el ROI de la campaña (EMV generado vs. inversión), para reportarle a la marca/canal el retorno de la estrategia.
7. Como Admin, quiero gestionar usuarios y asignarles rol (Admin/Analista/Cliente), para controlar quién ve y quién edita.
8. Como Admin, quiero cerrar o archivar una campaña, para congelar sus métricas históricas.

## Analista / Community

9. Como Analista, quiero pegar la URL de un contenido publicado y asociarlo a un talento y una campaña, para que sus métricas se empiecen a trackear.
10. Como Analista, quiero ver el detalle de engagement de cada publicación (likes, comentarios, shares, saves, views, caption, URL), para entender qué contenido funciona.
11. Como Analista, quiero ver el ER sobre seguidores y el ER sobre views de cada publicación, y compararlo contra el ER histórico/potencial del talento, para saber si ese contenido específico está por encima o por debajo de lo normal para esa persona.
12. Como Analista, quiero ver la tasa de visibilidad (views / audiencia) de cada contenido, para saber qué porcentaje de la audiencia del talento realmente vio la publicación.
13. Como Analista, quiero recibir una alerta cuando un contenido caiga por debajo de un umbral de desempeño (ej. ER 30% menor a su promedio), para poder actuar rápido.
14. Como Analista, quiero ver todos los videos de una campaña en una galería que reproduce en loop sin tener que entrar publicación por publicación, para revisar contenido rápido como en una presentación.
15. Como Analista, quiero agrupar y filtrar las métricas por talento, plataforma, tier y rango de fechas, para armar cortes específicos de análisis.
16. Como Analista, quiero ver un insight de "share of voice": qué % de toda la conversación (engagement total) de la campaña aporta cada talento, para identificar a los que más están moviendo la aguja.

## Cliente / Stakeholder

17. Como Cliente, quiero ver un dashboard resumen de la campaña (EMV total, ROI, top talentos, tendencia en el tiempo), sin necesidad de pedirle un reporte a nadie.
18. Como Cliente, quiero poder exportar el reporte de una campaña (PDF/Excel) con corte a una fecha, para compartirlo internamente.
19. Como Cliente, quiero ver el ranking semanal de talentos y cómo cambia semana a semana, para seguir la narrativa del show desde el dato.
20. Como Cliente, quiero navegar el contenido más relevante (top posts) directamente reproducible desde el dashboard, sin salir a TikTok/Instagram.

## Transversales (todos los roles)

21. Como usuario autenticado, quiero iniciar sesión y ver solo lo que mi rol permite, para que la información sensible (presupuestos, inversión) no sea visible para Cliente si el Admin así lo decide.
22. Como usuario, quiero que los datos se actualicen automáticamente cada cierto intervalo (no manualmente), para siempre ver información fresca sin depender de un scraping manual.

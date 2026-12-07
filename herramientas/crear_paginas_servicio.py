# -*- coding: utf-8 -*-
"""Genera las páginas de servicio de alexsuarez.es (para posicionar en Google) y paginas.css.

Uso:  python3 herramientas/crear_paginas_servicio.py .   (desde la carpeta de la web; necesita Python con Pillow)
- paginas.css = el CSS de index.html (mismo diseño) + el de las páginas de servicio.
- Cada página va en su carpeta (/video-para-empresas-a-coruna/index.html, etc.) para tener direcciones limpias.
Si cambias el diseño de index.html, vuelve a ejecutarlo para que las páginas sigan iguales.
"""
import html, io, json, os, re, sys

REPO = sys.argv[1]
SITE = 'https://alexsuarez.es'
TODAY = '2026-12-07'
WA = 'https://wa.me/34639762752'
TEL = '+34639762752'
IG = 'https://www.instagram.com/alexsuarez_11/'
UMAMI = '<script defer src="https://cloud.umami.is/script.js" data-website-id="496132da-e026-4dab-b417-7681883feb89" data-domains="alexsuarez.es,www.alexsuarez.es"></script>'
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230e1113'/%3E%3Ctext x='16' y='23' font-family='Arial,Helvetica,sans-serif' font-weight='700' font-size='20' text-anchor='middle' fill='%23ece8e1'%3EA%3C/text%3E%3C/svg%3E"

def a(s):
    return html.escape(s, quote=True)

def t(es, en, tag='span', cls=None, extra=''):
    c = ' class="%s"' % cls if cls else ''
    return '<%s%s%s data-en="%s">%s</%s>' % (tag, c, extra, a(en), es, tag)

# ---------- Trabajos (los mismos de la portada) ----------
WORKS = {
    'swell6': dict(es='Swell Surfboards – Modelo Anarchy', en='Swell Surfboards – Anarchy model',
                   role_es='Guion, dirección, rodaje, montaje y color', role_en='Script, direction, filming, editing and color grading',
                   base='/fotos/videos/video-6', poster='/images/poster-6.jpg', pw=853, ph=1280, pos='50% 40%'),
    'golf': dict(es='Campo de golf Guitiriz', en='Guitiriz golf course',
                 role_es='Iberik Hoteles · Guion, dirección, rodaje, montaje y color', role_en='Iberik Hoteles · Script, direction, filming, editing and color grading',
                 base='/videos/video-1', poster='/images/poster-1.jpg', pw=720, ph=1280, pos='50% 50%'),
    'wsl': dict(es='Campeonato WSL – Edommo Surf Pro Razo', en='WSL Championship – Edommo Surf Pro Razo',
                role_es='Agencia Spankys · Rodaje de las mangas', role_en='Agencia Spankys · Filming of the heats',
                base='/videos/video-2', poster='/images/poster-2.jpg', pw=1280, ph=960, pos='50% 50%'),
    'tnf': dict(es='Vídeo colaborativo con The North Face', en='Collaborative video with The North Face',
                role_es='Guion, dirección, rodaje, montaje y color', role_en='Script, direction, filming, editing and color grading',
                base='/videos/video-3', poster='/images/poster-3.jpg', pw=1280, ph=720, pos='50% 50%'),
    'swell4': dict(es='Contenido de marca para Swell Surfboards', en='Branded content for Swell Surfboards',
                   role_es='Producción continua', role_en='Ongoing production',
                   base='/videos/video-4', poster='/images/poster-4.jpg', pw=1280, ph=853, pos='50% 50%'),
    'smile': dict(es='SMILE BAND', en='SMILE BAND',
                  role_es='Caión Surf House · Guion, dirección, rodaje, montaje y color', role_en='Caión Surf House · Script, direction, filming, editing and color grading',
                  base='/videos/video-5', poster='/images/poster-5.jpg', pw=853, ph=1280, pos='50% 50%'),
}

PHOTOS = {
    1: ('Surfista cogiendo una ola de agua turquesa', 'Surfer riding a turquoise wave', 'Victor Bernardo', 'Maldivas · 2025', 'Maldives · 2025'),
    2: ('Mujer con unos prismáticos entre las rocas, junto a una cascada', 'Woman with binoculars among the rocks beside a waterfall', 'The North Face', 'Colaboración · 2026', 'Collaboration · 2026'),
    3: ('Mujer tumbada en una playa de arena blanca, con gafas de sol', 'Woman lying on a white-sand beach, wearing sunglasses', 'Warmouth eyewear', 'Promoción · 2025', 'Promotional · 2025'),
    4: ('Mujer posando en un embarcadero sobre agua verde, con una barca blanca al lado', 'Woman posing on a jetty above green water, with a small white boat beside her', 'Seaglass Design', 'Promoción · 2026', 'Promotional · 2026'),
    5: ('Guitarrista con sombrero y gafas de sol tocando en un escenario al aire libre', 'Guitarist in a hat and sunglasses playing on an outdoor stage', 'Smile Band', 'Evento · 2025', 'Event · 2025'),
    6: ('Mujer sentada junto a una tabla de surf en una caseta de madera', 'Woman sitting beside a surfboard in a wooden hut', 'VAZVA', 'Promoción · 2026', 'Promotional · 2026'),
    7: ('Mujer con un ramo de flores secas delante de una tela blanca, entre vegetación', 'Woman holding a bouquet of dried flowers in front of a white sheet, among greenery', 'Seaglass Design', 'Promoción · 2025', 'Promotional · 2025'),
    8: ('Retrato en blanco y negro de una joven sentada en el suelo', 'Black-and-white portrait of a young woman sitting on the floor', 'Book fotográfico', 'Promoción', 'Promotional'),
}

def work_card(key):
    w = WORKS[key]
    return ('<button class="lp-work" type="button" data-hd="{b}-hd.mp4" data-m="{b}-m.mp4" data-title="{tes}" data-title-en="{ten}" aria-label="Reproducir: {tes}" data-en-aria-label="Play: {ten}">'
            '<img class="lp-poster" src="{p}" alt="" width="{pw}" height="{ph}" loading="lazy" decoding="async" style="object-position:{pos}">'
            '<video class="lp-prev" data-src="{b}-preview.mp4" data-src-m="{b}-preview-m.mp4" muted loop playsinline preload="none" aria-hidden="true"></video>'
            '<span class="lp-play" aria-hidden="true"></span>'
            '<span class="lp-cap"><span class="lp-cap-t" data-en="{ten}">{tes}</span><span class="mono" data-en="{ren}">{res}</span></span>'
            '</button>').format(b=w['base'], p=w['poster'], pw=w['pw'], ph=w['ph'], pos=w['pos'], tes=a(w['es']), ten=a(w['en']), res=w['role_es'], ren=a(w['role_en']))

def photo_card(n):
    alt_es, alt_en, title, pl_es, pl_en = PHOTOS[n]
    from PIL import Image
    w, h = Image.open(os.path.join(REPO, 'images/foto-%02d-1600.jpg' % n)).size
    return ('<button class="lp-photo" type="button" data-full="/images/foto-{n:02d}.jpg" data-title="{t} · {pe}" data-title-en="{t} · {pn}" aria-label="Ampliar foto: {ae}" data-en-aria-label="Enlarge photo: {an}">'
            '<img src="/images/foto-{n:02d}-800.jpg" srcset="/images/foto-{n:02d}-800.jpg 800w, /images/foto-{n:02d}-1600.jpg 1600w" sizes="(max-width: 760px) 50vw, 400px" alt="{ae}" data-en-alt="{an}" width="{w}" height="{h}" loading="lazy" decoding="async">'
            '<span class="lp-cap"><span class="lp-cap-t">{t}</span><span class="mono" data-en="{pn}">{pe}</span></span>'
            '</button>').format(n=n, w=w, h=h, t=a(title), pe=a(pl_es), pn=a(pl_en), ae=a(alt_es), an=a(alt_en))

# ---------- Contenido de cada página ----------
PAGES = [
  dict(
    slug='video-para-empresas-a-coruna',
    short_es='Vídeo para empresas', short_en='Video for businesses',
    title_es='Vídeo para empresas en A Coruña y Galicia · Alex Suárez',
    title_en='Video for businesses in A Coruña and Galicia · Alex Suárez',
    desc_es='Videógrafo en A Coruña: vídeo corporativo, de producto, de eventos y para redes, para empresas y marcas de toda Galicia. Guion, rodaje, montaje y color.',
    desc_en='Videographer in A Coruña: corporate, product, event and social media video for businesses and brands across Galicia. Script, filming, editing and color.',
    service_type='Vídeo para empresas y marcas',
    kicker=('Videógrafo · A Coruña y Galicia', 'Videographer · A Coruña and Galicia'),
    h1=('Vídeo para empresas y marcas en A Coruña', 'Video for businesses and brands in A Coruña'),
    lead=('Vídeos corporativos, de producto, de eventos y para redes, con acabado de cine. Me encargo de todo el proceso: guion, rodaje, montaje y color.',
          'Corporate, product, event and social media videos with a cinematic finish. I handle the whole process: script, filming, editing and color.'),
    hero=dict(src='/images/poster-3.jpg', w=1280, h=720, pos='50% 50%', alt=('Fotograma del vídeo colaborativo con The North Face', 'Still from the collaborative video with The North Face')),
    what_h=('Qué vídeos hago', 'What I make'),
    what=[
      ('Vídeo corporativo', 'Corporate video', 'Presenta tu empresa, tu equipo o tus instalaciones con un vídeo claro y cuidado, para tu web, tus redes o tus presentaciones.', 'Present your company, your team or your premises with a clear, polished film for your website, social media or presentations.'),
      ('Producto y campañas', 'Product and campaigns', 'Piezas que enseñan lo que vendes y cómo se usa, para lanzamientos, anuncios y tiendas online. Como el vídeo del modelo Anarchy de Swell Surfboards.', 'Films that show what you sell and how it is used, for launches, ads and online shops. Like the Anarchy model video for Swell Surfboards.'),
      ('Eventos y competiciones', 'Events and competitions', 'Cobertura de eventos, conciertos y campeonatos, como las mangas del campeonato WSL Edommo Surf Pro Razo para Agencia Spankys.', 'Coverage of events, concerts and championships, such as the heats of the WSL Edommo Surf Pro Razo for Agencia Spankys.'),
      ('Contenido para redes', 'Social media content', 'Piezas cortas en vertical u horizontal, con ritmo y calidad de cine, pensadas para Instagram, TikTok o YouTube.', 'Short vertical or horizontal pieces with pace and cinematic quality, made for Instagram, TikTok or YouTube.'),
    ],
    works_h=('Vídeos para empresas y marcas', 'Videos for businesses and brands'),
    works=['golf', 'swell6', 'wsl', 'tnf'],
    photos=None,
    why_h=('Por qué trabajar conmigo', 'Why work with me'),
    why=[
      ('Una sola persona, de principio a fin', 'One person, start to finish', 'Hablas siempre conmigo: escribo el guion, dirijo, grabo, monto y hago el color. Sin intermediarios.', 'You always deal with me: I write the script, direct, film, edit and grade. No middlemen.'),
      ('Mirada de diseño', 'A designer\'s eye', 'Soy ingeniero de diseño industrial: cuido la composición, el color y cada detalle como si fuera un producto.', 'I\'m an industrial design engineer: I take care of composition, color and every detail as if it were a product.'),
      ('Toda Galicia', 'All of Galicia', 'Tengo mi base en A Coruña y he rodado en Guitiriz, Razo, Caión o Malpica. Me desplazo a donde esté el proyecto.', 'I\'m based in A Coruña and have filmed in Guitiriz, Razo, Caión and Malpica. I travel wherever the project is.'),
    ],
    steps_h=('Cómo trabajo', 'How I work'),
    steps=[
      ('Conversación', 'Conversation', 'Entiendo qué necesitas y qué quieres transmitir.', 'I learn what you need and what you want to convey.'),
      ('Planteamiento', 'Planning', 'Defino la idea, el estilo y el plan de rodaje.', 'I define the idea, the style and the shooting plan.'),
      ('Rodaje', 'Filming', 'Grabo con calma y con el equipo adecuado para cada proyecto.', 'I shoot with care, using the right equipment for each project.'),
      ('Montaje y entrega', 'Editing and delivery', 'Edito, ajusto el color y el sonido, y te lo entrego listo para usar.', 'I edit, color grade and balance the sound, then deliver it ready to use.'),
    ],
    faq=[
      ('¿Trabajas fuera de A Coruña?', 'Do you work outside A Coruña?', 'Sí. Tengo mi base en A Coruña y me desplazo a cualquier punto de Galicia, o fuera de ella, si el proyecto lo pide.', 'Yes. I\'m based in A Coruña and travel anywhere in Galicia, or beyond, if the project needs it.'),
      ('¿Cuánto cuesta un vídeo para una empresa?', 'How much does a business video cost?', 'Depende de la duración, de los días de rodaje y de lo que haga falta (guion, localizaciones, música…). Cuéntame tu idea y te respondo con una propuesta, sin compromiso.', 'It depends on the length, the shooting days and what is needed (script, locations, music…). Tell me your idea and I\'ll reply with a proposal, no obligation.'),
      ('¿En qué formatos lo entregas?', 'What formats do you deliver?', 'En el que vayas a usar: horizontal para la web o vertical para redes, y en calidad de hasta 4K.', 'Whatever you will use: horizontal for the web or vertical for social media, in up to 4K quality.'),
      ('¿Haces también las fotos?', 'Do you also take the photos?', 'Sí. Puedo hacer en el mismo rodaje las fotos para tu web, tu catálogo o tus redes.', 'Yes. I can take the photos for your website, catalogue or social media during the same shoot.'),
    ],
  ),
  dict(
    slug='fotografo-a-coruna',
    short_es='Fotógrafo en A Coruña', short_en='Photographer in A Coruña',
    title_es='Fotógrafo en A Coruña: marcas, producto y retratos · Alex Suárez',
    title_en='Photographer in A Coruña: brands, product and portraits · Alex Suárez',
    desc_es='Fotógrafo en A Coruña para marcas y particulares: fotografía de producto y campañas, retratos, books y eventos en toda Galicia, con luz natural y color de cine.',
    desc_en='Photographer in A Coruña for brands and private clients: product and campaign photography, portraits, books and events across Galicia, with natural light and cinematic color.',
    service_type='Fotografía profesional',
    kicker=('Fotografía · A Coruña y Galicia', 'Photography · A Coruña and Galicia'),
    h1=('Fotógrafo en A Coruña', 'Photographer in A Coruña'),
    lead=('Fotografía para marcas y para particulares: campañas, producto, retratos y eventos, con luz natural y un color cuidado.',
          'Photography for brands and private clients: campaigns, product, portraits and events, with natural light and carefully crafted color.'),
    hero=dict(src='/images/foto-04-1600.jpg', w=1600, h=1067, pos='50% 50%', alt=('Mujer posando en un embarcadero sobre agua verde, sesión para Seaglass Design', 'Woman posing on a jetty above green water, shoot for Seaglass Design')),
    what_h=('Qué fotografío', 'What I photograph'),
    what=[
      ('Marcas y producto', 'Brands and product', 'Campañas y fotos de producto para web, catálogo y redes, como las de Seaglass Design, Warmouth Eyewear o VAZVA.', 'Campaigns and product photos for websites, catalogues and social media, like those for Seaglass Design, Warmouth Eyewear and VAZVA.'),
      ('Retratos y books', 'Portraits and books', 'Sesiones para personas, parejas y familias, y books fotográficos, con las fotos editadas y listas para usar.', 'Sessions for individuals, couples and families, and photo books, with edited photos ready to use.'),
      ('Eventos y conciertos', 'Events and concerts', 'Reportajes de eventos y directos que cuentan lo que pasó, como el concierto de Smile Band.', 'Event and live music coverage that tells the story of the day, like the Smile Band concert.'),
      ('Surf y outdoor', 'Surf and outdoor', 'Fotografía de surf, deporte y aventura, en la costa gallega y de viaje.', 'Surf, sport and adventure photography, on the Galician coast and abroad.'),
    ],
    works_h=None, works=None,
    photos_h=('Algunas fotos', 'A few photos'),
    photos=[4, 3, 6, 7, 5, 8],
    why_h=('Cómo fotografío', 'How I shoot'),
    why=[
      ('Luz natural', 'Natural light', 'Busco la luz y el lugar que mejor van a tu marca o a tu sesión, en exterior o en el sitio que elijas.', 'I look for the light and the place that suit your brand or session best, outdoors or wherever you choose.'),
      ('Color de cine', 'Cinematic color', 'Edito cada foto a mano, con un color coherente en toda la serie.', 'I edit every photo by hand, with consistent color across the whole set.'),
      ('Foto y vídeo a la vez', 'Photo and video together', 'Si lo necesitas, hago en la misma sesión las fotos y el vídeo, con el mismo estilo.', 'If you need it, I can shoot the photos and the video in the same session, in the same style.'),
    ],
    steps_h=('Cómo es una sesión', 'How a session works'),
    steps=[
      ('Hablamos', 'We talk', 'Me cuentas qué necesitas y para qué vas a usar las fotos.', 'You tell me what you need and what the photos are for.'),
      ('Preparamos', 'We prepare', 'Elegimos el lugar, la hora de luz y el estilo.', 'We choose the place, the time of light and the style.'),
      ('Sesión', 'The shoot', 'Fotografío con calma, para que todo salga natural.', 'I shoot calmly, so everything feels natural.'),
      ('Edición y entrega', 'Editing and delivery', 'Te entrego las fotos editadas, en alta resolución y listas para usar.', 'I deliver the edited photos in high resolution, ready to use.'),
    ],
    faq=[
      ('¿Dónde hacemos la sesión?', 'Where do we do the shoot?', 'En exterior, con luz natural, o en el lugar que elijas: en A Coruña o en cualquier punto de Galicia.', 'Outdoors in natural light, or wherever you choose: in A Coruña or anywhere in Galicia.'),
      ('¿Las fotos vienen editadas?', 'Are the photos edited?', 'Sí. Te entrego las fotos editadas y en alta resolución, listas para la web, las redes o para imprimir.', 'Yes. You get the edited photos in high resolution, ready for the web, social media or print.'),
      ('¿Cómo pido presupuesto?', 'How do I ask for a quote?', 'Escríbeme por WhatsApp o desde el formulario de contacto. Te respondo en menos de 48 horas.', 'Message me on WhatsApp or through the contact form. I reply within 48 hours.'),
    ],
  ),
  dict(
    slug='fotografia-y-video-de-surf-galicia',
    short_es='Surf en Galicia', short_en='Surf in Galicia',
    title_es='Fotografía y vídeo de surf en Galicia · Alex Suárez',
    title_en='Surf photography and video in Galicia · Alex Suárez',
    desc_es='Fotógrafo y videógrafo de surf en Galicia: contenido para marcas de surf, escuelas, surf camps y campeonatos. Rodajes en Razo, Caión, Malpica y toda la costa gallega.',
    desc_en='Surf photographer and videographer in Galicia: content for surf brands, schools, surf camps and contests. Shoots in Razo, Caión, Malpica and all along the Galician coast.',
    service_type='Fotografía y vídeo de surf',
    kicker=('Surf · Outdoor · Marcas', 'Surf · Outdoor · Brands'),
    h1=('Fotografía y vídeo de surf en Galicia', 'Surf photography and video in Galicia'),
    lead=('Contenido de surf para marcas, escuelas, surf camps y competiciones, rodado en la costa gallega con calidad de cine.',
          'Surf content for brands, schools, surf camps and competitions, shot on the Galician coast with cinematic quality.'),
    hero=dict(src='/images/servicio-3.jpg', w=2367, h=1578, pos='50% 50%', alt=('Surfista en una ola, fotograma de una pieza corta', 'Surfer on a wave, still from a short piece')),
    what_h=('Para quién trabajo', 'Who I work with'),
    what=[
      ('Marcas de surf', 'Surf brands', 'Contenido de marca y vídeos de producto, como la producción continua para Swell Surfboards y el vídeo de su modelo Anarchy.', 'Branded content and product videos, like the ongoing production for Swell Surfboards and the video for their Anarchy model.'),
      ('Surf camps y escuelas', 'Surf camps and schools', 'Fotos y vídeos para la web, las redes y las campañas, como los de Raz Surf Camp o Caión Surf House.', 'Photos and videos for websites, social media and campaigns, like those for Raz Surf Camp and Caión Surf House.'),
      ('Campeonatos', 'Contests', 'Rodaje de mangas y del ambiente de la prueba, como en el campeonato WSL Edommo Surf Pro Razo para Agencia Spankys.', 'Filming of the heats and the atmosphere of the event, as at the WSL Edommo Surf Pro Razo for Agencia Spankys.'),
      ('Surfistas', 'Surfers', 'Fotos y vídeo de tus sesiones para tu perfil, tus patrocinadores o simplemente para guardarlas, aquí o de viaje.', 'Photos and video of your sessions for your profile, your sponsors or simply to keep, here or on a trip.'),
    ],
    works_h=('Trabajos de surf y outdoor', 'Surf and outdoor work'),
    works=['swell6', 'wsl', 'swell4', 'smile', 'tnf'],
    photos=None,
    why_h=('En la costa gallega', 'On the Galician coast'),
    why=[
      ('Galicia, ola a ola', 'Galicia, wave by wave', 'He rodado en Razo, Caión y Malpica, y me muevo por toda la costa gallega.', 'I\'ve filmed in Razo, Caión and Malpica, and I move all along the Galician coast.'),
      ('Ritmo de surf, acabado de cine', 'Surf pace, cinematic finish', 'Montaje con el ritmo del agua y un color que respeta la luz atlántica.', 'Editing with the rhythm of the water and color that respects the Atlantic light.'),
      ('Todo en una persona', 'All in one person', 'Guion, rodaje, montaje y color: hablas siempre conmigo.', 'Script, filming, editing and color: you always deal with me.'),
    ],
    steps_h=None, steps=None,
    faq=[
      ('¿Trabajas con escuelas y surf camps?', 'Do you work with schools and surf camps?', 'Sí, como Raz Surf Camp o Caión Surf House: fotos y vídeos para su web, sus redes y sus campañas.', 'Yes, like Raz Surf Camp and Caión Surf House: photos and videos for their website, social media and campaigns.'),
      ('¿Puedes cubrir un campeonato?', 'Can you cover a contest?', 'Sí. He grabado las mangas del campeonato WSL Edommo Surf Pro Razo. Cuéntame las fechas y lo que necesitas.', 'Yes. I filmed the heats of the WSL Edommo Surf Pro Razo. Tell me the dates and what you need.'),
      ('¿Solo trabajas en Galicia?', 'Do you only work in Galicia?', 'Mi base está en A Coruña, pero viajo cuando el proyecto lo pide: también he fotografiado surf en Maldivas.', 'I\'m based in A Coruña, but I travel when the project needs it: I\'ve also photographed surf in the Maldives.'),
    ],
  ),
]

# ---------- Piezas comunes ----------
def header():
    return '''<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="/" aria-label="Alex Suárez, ir al inicio" data-en-aria-label="Alex Suárez, home"><span class="brand-name">Alex Suárez</span></a>
    <nav class="menu" aria-label="Secciones" data-en-aria-label="Sections">
      <a href="/#trabajos" data-en="Work">Trabajos</a>
      <a href="/#fotos" data-en="Photos">Fotos</a>
      <a href="/#sobre-mi" data-en="About">Sobre mí</a>
    </nav>
    <div class="hdr-right">
      <div class="lang" role="group" aria-label="Idioma / Language"><button type="button" data-lang="es" lang="es" aria-pressed="true" title="Español">ES</button><button type="button" data-lang="en" lang="en" aria-pressed="false" title="English">EN</button></div>
      <a class="hdr-ig" href="%(ig)s" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9" fill="currentColor" stroke="none"/></svg></a>
      <a class="btn solid sm" href="#contacto" data-en="Contact">Contacto</a>
      <button class="nav-toggle" id="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-panel" aria-label="Menú" data-en-aria-label="Menu"><svg class="bars" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7.5h16M4 12h16M4 16.5h16"/></svg><svg class="x" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button>
    </div>
    <nav class="nav-panel" id="nav-panel" hidden aria-label="Secciones" data-en-aria-label="Sections">
      <a href="/#trabajos" data-en="Work">Trabajos</a>
      <a href="/#fotos" data-en="Photos">Fotos</a>
      <a href="/#sobre-mi" data-en="About">Sobre mí</a>
      <a href="#contacto" data-en="Contact">Contacto</a>
      <i aria-hidden="true"></i>
      <a href="%(ig)s" target="_blank" rel="noopener">Instagram</a>
    </nav>
  </div>
</header>''' % {'ig': IG}

def footer_services(current=None):
    links = []
    for p in PAGES:
        cur = ' aria-current="page"' if p['slug'] == current else ''
        links.append('<a class="mono" href="/%s/"%s data-en="%s">%s</a>' % (p['slug'], cur, a(p['short_en']), p['short_es']))
    return '<nav class="foot-svc" aria-label="Servicios" data-en-aria-label="Services">%s</nav>' % ''.join(links)

def footer(current):
    return '''<footer>
  <div class="wrap">
    %s
    <span class="mono">Alex Suárez · A Coruña</span>
    <a class="mono" href="%s" target="_blank" rel="noopener">Instagram</a>
    <span class="foot-legal"><a class="mono" href="/legal.html#aviso-legal" data-en="Legal notice">Aviso legal</a><a class="mono" href="/legal.html#privacidad" data-en="Privacy">Privacidad</a><a class="mono" href="/legal.html#cookies" data-en="Cookies">Cookies</a></span>
    <span class="mono">© 2026</span>
  </div>
</footer>''' % (footer_services(current), IG)

SCRIPT = r'''<script>
/* Idioma (igual que en la portada): español por defecto o inglés; se recuerda la elección. */
(function () {
  var KEY = 'idioma', root = document.documentElement;
  var META = { es: { title: document.title, desc: (document.querySelector('meta[name="description"]') || {}).content || '' }, en: %(meta_en)s };
  var ATTRS = ['aria-label', 'alt', 'placeholder', 'title'];
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function first() {
    var q = (location.search.match(/[?&]lang=(es|en)\b/) || [])[1]; if (q) return q;
    var s = saved(); if (s === 'es' || s === 'en') return s;
    return /^en\b/i.test(navigator.language || '') ? 'en' : 'es';
  }
  var L = window.L = {
    lang: 'es',
    title: function (el) { return (L.lang === 'en' && el.getAttribute('data-title-en')) || el.getAttribute('data-title') || ''; },
    apply: function () {
      var en = L.lang === 'en', sel = '[data-en]' + ATTRS.map(function (a) { return ',[data-en-' + a + ']'; }).join('');
      Array.prototype.forEach.call(document.querySelectorAll(sel), function (el) {
        if (el.hasAttribute('data-en')) {
          if (!el.hasAttribute('data-es')) el.setAttribute('data-es', el.innerHTML);
          el.innerHTML = en ? el.getAttribute('data-en') : el.getAttribute('data-es');
        }
        ATTRS.forEach(function (a) {
          var k = 'data-en-' + a; if (!el.hasAttribute(k)) return;
          if (!el.hasAttribute('data-es-' + a)) el.setAttribute('data-es-' + a, el.getAttribute(a) || '');
          el.setAttribute(a, en ? el.getAttribute(k) : el.getAttribute('data-es-' + a));
        });
      });
    },
    set: function (lang, remember) {
      if (lang !== 'es' && lang !== 'en') return;
      L.lang = lang; root.lang = lang; L.apply();
      document.title = META[lang].title;
      var m = document.querySelector('meta[name="description"]'); if (m && META[lang].desc) m.setAttribute('content', META[lang].desc);
      Array.prototype.forEach.call(document.querySelectorAll('.lang button'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-lang') === lang ? 'true' : 'false'); });
      if (remember) { try { localStorage.setItem(KEY, lang); } catch (e) {} }
    }
  };
  Array.prototype.forEach.call(document.querySelectorAll('.lang button'), function (b) { b.addEventListener('click', function () { L.set(b.getAttribute('data-lang'), true); }); });
  var f = first(); if (f !== 'es') L.set(f, false);
})();

/* Menú del móvil y cabecera de cristal al bajar */
(function () {
  var b = document.getElementById('nav-toggle'), p = document.getElementById('nav-panel'), h = document.querySelector('.site-header');
  function open(v) { p.hidden = !v; b.setAttribute('aria-expanded', v ? 'true' : 'false'); }
  b.addEventListener('click', function (e) { e.stopPropagation(); open(p.hidden); });
  p.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) open(false); });
  document.addEventListener('click', function (e) { if (!p.hidden && !p.contains(e.target) && !b.contains(e.target)) open(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !p.hidden) { open(false); b.focus(); } });
  function stuck() { h.classList.toggle('is-stuck', window.scrollY > 24); if (!p.hidden) open(false); }
  window.addEventListener('scroll', stuck, { passive: true }); stuck();
})();

/* Trabajos: clip corto sin sonido cuando la tarjeta se ve; al pulsar, el vídeo completo con sonido.
   Fotos: al pulsar, la foto grande. Respeta "Pausar animaciones" de la portada y el ahorro de datos. */
(function () {
  var mobile = window.matchMedia('(max-width: 760px)').matches;
  var still = (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) || !!(navigator.connection && navigator.connection.saveData);
  try { var s = localStorage.getItem('animaciones-pausadas'); if (s === '1') still = true; else if (s === '0') still = false; } catch (e) {}
  var cards = Array.prototype.slice.call(document.querySelectorAll('.lp-work'));
  if (!still && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target.querySelector('.lp-prev');
        if (e.isIntersecting) {
          if (!v.src) { v.src = mobile ? v.getAttribute('data-src-m') : v.getAttribute('data-src'); v.addEventListener('playing', function () { e.target.classList.add('is-ready'); }, { once: true }); }
          var p = v.play(); if (p && p.catch) p.catch(function () {});
        } else if (v.src) v.pause();
      });
    }, { threshold: .35 });
    cards.forEach(function (c) { io.observe(c); });
  }
  var dlg = document.getElementById('lp-viewer'), stage = document.getElementById('lp-stage'), info = document.getElementById('lp-info'), last = null;
  function show(el, node) {
    last = el; stage.innerHTML = ''; stage.appendChild(node); info.textContent = L.title(el);
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  }
  function close() { stage.innerHTML = ''; if (dlg.open && dlg.close) dlg.close(); else dlg.removeAttribute('open'); if (last) last.focus(); }
  cards.forEach(function (c) {
    c.addEventListener('click', function () {
      var v = document.createElement('video');
      v.controls = true; v.autoplay = true; v.playsInline = true; v.setAttribute('playsinline', '');
      v.poster = c.querySelector('.lp-poster').getAttribute('src');
      v.src = mobile ? c.getAttribute('data-m') : c.getAttribute('data-hd');
      show(c, v);
      if (window.umami) try { umami.track('Vídeo abierto (página servicio)', { video: c.getAttribute('data-title') }); } catch (e) {}
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll('.lp-photo'), function (c) {
    c.addEventListener('click', function () {
      var im = document.createElement('img'); im.src = c.getAttribute('data-full'); im.alt = c.querySelector('img').alt;
      show(c, im);
    });
  });
  document.getElementById('lp-close').addEventListener('click', close);
  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  dlg.addEventListener('close', function () { stage.innerHTML = ''; });
})();
</script>'''

CSS_EXTRA = r'''
/* ===================== PÁGINAS DE SERVICIO (vídeo para empresas, fotógrafo, surf) ===================== */
.lp-hero { position: relative; isolation: isolate; overflow: hidden; margin-top: calc(-1 * var(--hdr)); min-height: calc(clamp(440px, 72svh, 720px) + var(--hdr)); display: flex; align-items: flex-end; background: var(--panel); border-bottom: 1px solid var(--line); }
.lp-hero > img { position: absolute; inset: 0; z-index: -2; width: 100%; height: 100%; object-fit: cover; }
.lp-hero::after { content: ""; position: absolute; inset: 0; z-index: -1; pointer-events: none; background:
  linear-gradient(to bottom, rgba(0,0,0,.45), rgba(0,0,0,0) calc(var(--hdr) + 90px)),
  linear-gradient(90deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 70%),
  linear-gradient(to top, rgba(0,0,0,.72), rgba(0,0,0,0) 60%); }
.lp-hero .wrap { padding-block: calc(28px + var(--hdr)) clamp(30px, 6vh, 56px); text-shadow: 0 1px 24px rgba(0,0,0,.45); }
.crumbs { margin: 0 0 18px; color: rgba(236,232,225,.75); }
.crumbs a { color: inherit; text-decoration: none; border-bottom: 1px solid rgba(236,232,225,.3); }
.crumbs a:hover { color: var(--ink); border-color: var(--ink); }
.lp-kicker { margin: 0 0 12px; color: rgba(236,232,225,.85); }
.lp-hero h1 { max-width: 16ch; font-size: clamp(34px, 5.4vw, 72px); line-height: 1.02; letter-spacing: .01em; text-transform: uppercase; text-wrap: balance; }
.lp-lead { margin: 18px 0 0; max-width: 46ch; font-size: clamp(17px, 1.5vw, 20px); text-wrap: pretty; }
.lp-btns { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 26px; text-shadow: none; }

.lp-sec-head { margin-bottom: clamp(24px, 3.4vw, 40px); }
.lp-what { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(14px, 2vw, 22px); }
.lp-what article { padding: clamp(20px, 2.6vw, 32px); background: var(--panel); border: 1px solid var(--line); border-radius: var(--r-lg); }
.lp-what h3, .lp-why h3 { margin: 0 0 8px; font-weight: 600; font-size: clamp(18px, 1.6vw, 21px); letter-spacing: -.005em; }
.lp-what p, .lp-why p { margin: 0; font-size: 15.5px; line-height: 1.55; color: var(--muted); max-width: 52ch; }

.lp-works { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: clamp(12px, 1.6vw, 18px); }
.lp-work, .lp-photo { position: relative; display: block; width: 100%; padding: 0; border: 0; overflow: hidden; border-radius: var(--r-lg); background: var(--panel); cursor: pointer; text-align: left; -webkit-tap-highlight-color: transparent; }
.lp-work { aspect-ratio: 4 / 5; }
.lp-work .lp-poster, .lp-work .lp-prev { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: opacity .35s, transform .8s ease; }
.lp-work .lp-prev { opacity: 0; }
.lp-work.is-ready .lp-prev { opacity: 1; }
.lp-work:hover .lp-poster, .lp-work:hover .lp-prev, .lp-photo:hover img { transform: scale(1.03); }
.lp-work::after, .lp-photo::after { content: ""; position: absolute; inset: 0; pointer-events: none; background: linear-gradient(to top, rgba(0,0,0,.78), rgba(0,0,0,0) 55%); }
.lp-play { position: absolute; z-index: 2; left: 50%; top: 44%; width: 52px; height: 52px; transform: translate(-50%, -50%); border-radius: 50%; border: 1px solid rgba(240,229,205,.7); display: grid; place-items: center; transition: background .25s; }
.lp-play::before { content: ""; margin-left: 3px; border-left: 11px solid var(--ink); border-top: 7px solid transparent; border-bottom: 7px solid transparent; }
.lp-work:hover .lp-play { background: rgba(236,232,225,.14); }
.lp-cap { position: absolute; z-index: 2; left: 16px; right: 16px; bottom: 14px; display: grid; gap: 4px; pointer-events: none; }
.lp-cap-t { font-weight: 600; font-size: clamp(17px, 1.5vw, 20px); line-height: 1.15; color: #f3ead6; text-wrap: balance; }
.lp-cap .mono { color: rgba(240,229,205,.8); font-size: 12.5px; line-height: 1.35; }
.lp-photos { columns: 3; column-gap: clamp(10px, 1.4vw, 16px); }
.lp-photo { break-inside: avoid; margin-bottom: clamp(10px, 1.4vw, 16px); }
.lp-photo img { display: block; width: 100%; height: auto; transition: transform .8s ease; }

.lp-why { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: clamp(18px, 3vw, 40px); padding-top: clamp(22px, 3vw, 32px); border-top: 1px solid var(--line); }

.lp-steps { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; counter-reset: step; }
.lp-steps li { counter-increment: step; padding: 20px 20px 22px; border: 1px solid var(--line); border-radius: var(--r-lg); }
.lp-steps li::before { content: counter(step, decimal-leading-zero); display: block; margin-bottom: 14px; font-size: 13px; font-weight: 500; color: var(--rec); font-variant-numeric: tabular-nums; }
.lp-steps h3 { margin: 0 0 6px; font-weight: 600; font-size: 18px; }
.lp-steps p { margin: 0; font-size: 15px; line-height: 1.5; color: var(--muted); }

.lp-faq { max-width: 820px; }
.lp-faq details { border-top: 1px solid var(--line); }
.lp-faq details:last-child { border-bottom: 1px solid var(--line); }
.lp-faq summary { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 20px 2px; cursor: pointer; list-style: none; font-weight: 600; font-size: clamp(17px, 1.5vw, 19px); }
.lp-faq summary::-webkit-details-marker { display: none; }
.lp-faq summary::after { content: "+"; flex: none; font-weight: 400; font-size: 24px; line-height: 1; color: var(--muted); transition: transform .25s; }
.lp-faq details[open] summary::after { transform: rotate(45deg); }
.lp-faq details p { margin: -6px 0 22px; max-width: 64ch; color: var(--muted); }

.lp-more { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.lp-more a { display: grid; gap: 6px; padding: 22px 24px; border: 1px solid var(--line); border-radius: var(--r-lg); text-decoration: none; transition: background .25s, border-color .25s; }
.lp-more a:hover { background: var(--panel); border-color: var(--muted); }
.lp-more b { font-weight: 600; font-size: 19px; }
.lp-more span { color: var(--muted); font-size: 15px; }

/* Visor de vídeo y foto de las páginas de servicio */
.lp-viewer { width: min(1200px, 94vw); max-width: none; max-height: 92svh; padding: 0; border: 0; background: transparent; color: var(--ink); overflow: visible; }
.lp-viewer::backdrop { background: rgba(8, 10, 11, .92); }
.lp-viewer .stage { display: grid; place-items: center; }
.lp-viewer video, .lp-viewer img { width: auto; max-width: 100%; max-height: 80svh; border-radius: var(--r-md); background: #000; }
.lp-viewer .bar2 { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; }
.lp-viewer .bar2 span { color: var(--muted); }


@media (max-width: 900px) {
  .lp-why { grid-template-columns: 1fr; }
  .lp-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  .lp-hero { min-height: calc(clamp(420px, 78svh, 620px) + var(--hdr)); }
  .lp-hero h1 { font-size: clamp(30px, 9vw, 42px); }
  .lp-lead { font-size: 16px; }
  .lp-what { grid-template-columns: 1fr; }
  .lp-works { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .lp-work { border-radius: 14px; }
  .lp-play { width: 42px; height: 42px; top: 30%; }
  .lp-cap { left: 12px; right: 12px; bottom: 10px; }
  .lp-cap-t { font-size: 15px; }
  .lp-cap .mono { font-size: 11.5px; }
  .lp-photos { columns: 2; column-gap: 8px; }
  .lp-photo { border-radius: 12px; margin-bottom: 8px; }
  .lp-photo .lp-cap { display: none; }
  .lp-photo::after { display: none; }
  .lp-steps { grid-template-columns: 1fr; }
  .lp-more { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) { .lp-work .lp-poster, .lp-work .lp-prev, .lp-photo img { transition: none; } }
'''

def jsonld(p):
    url = '%s/%s/' % (SITE, p['slug'])
    data = [
      {"@context": "https://schema.org", "@type": "Service", "@id": url + "#servicio",
       "name": p['h1'][0], "serviceType": p['service_type'], "description": p['desc_es'], "url": url,
       "provider": {"@id": SITE + "/#negocio"},
       "areaServed": [{"@type": "City", "name": "A Coruña"}, {"@type": "AdministrativeArea", "name": "Galicia"}],
       "image": SITE + p['hero']['src']},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": p['short_es'], "item": url}]},
    ]
    return '\n'.join('<script type="application/ld+json">\n%s\n</script>' % json.dumps(d, ensure_ascii=False, indent=2) for d in data)

def section(head, body, sid=None, extra_cls=''):
    i = ' id="%s"' % sid if sid else ''
    c = ' class="%s"' % extra_cls if extra_cls else ''
    return '<section%s%s>\n    <div class="wrap">\n      <div class="lp-sec-head">%s</div>\n      %s\n    </div>\n  </section>' % (i, c, t(head[0], head[1], 'h2'), body)

def build_page(p):
    url = '%s/%s/' % (SITE, p['slug'])
    h = p['hero']
    parts = []
    # Portada
    parts.append('''<section class="lp-hero">
    <img src="%s" alt="%s" data-en-alt="%s" width="%d" height="%d" fetchpriority="high" decoding="async" style="object-position:%s">
    <div class="wrap">
      <p class="crumbs mono"><a href="/" data-en="Home">Inicio</a> / %s</p>
      %s
      %s
      %s
      <div class="lp-btns"><a class="btn solid" href="#contacto" data-en="Ask for a quote">Pedir presupuesto</a><a class="btn" href="%s" data-en="%s">%s</a></div>
    </div>
  </section>''' % (h['src'], a(h['alt'][0]), a(h['alt'][1]), h['w'], h['h'], h['pos'],
                   t(p['short_es'], p['short_en']),
                   t(p['kicker'][0], p['kicker'][1], 'p', 'lp-kicker mono'),
                   t(p['h1'][0], p['h1'][1], 'h1'),
                   t(p['lead'][0], p['lead'][1], 'p', 'lp-lead'),
                   '#trabajos' if p.get('works') else '#fotos',
                   'View work' if p.get('works') else 'View photos',
                   'Ver trabajos' if p.get('works') else 'Ver fotos'))
    # Qué hago
    items = ''.join('<article>%s%s</article>' % (t(x[0], x[1], 'h3'), t(x[2], x[3], 'p')) for x in p['what'])
    parts.append(section(p['what_h'], '<div class="lp-what">%s</div>' % items))
    # Trabajos o fotos
    if p.get('works'):
        parts.append(section(p['works_h'], '<div class="lp-works">%s</div>' % ''.join(work_card(k) for k in p['works']), 'trabajos'))
    if p.get('photos'):
        parts.append(section(p['photos_h'], '<div class="lp-photos">%s</div>' % ''.join(photo_card(n) for n in p['photos']), 'fotos'))
    # Por qué / cómo
    why = ''.join('<div>%s%s</div>' % (t(x[0], x[1], 'h3'), t(x[2], x[3], 'p')) for x in p['why'])
    parts.append(section(p['why_h'], '<div class="lp-why">%s</div>' % why))
    if p.get('steps'):
        st = ''.join('<li>%s%s</li>' % (t(x[0], x[1], 'h3'), t(x[2], x[3], 'p')) for x in p['steps'])
        parts.append(section(p['steps_h'], '<ol class="lp-steps">%s</ol>' % st))
    # Preguntas
    fq = ''.join('<details><summary data-en="%s">%s</summary>%s</details>' % (a(x[1]), x[0], t(x[2], x[3], 'p')) for x in p['faq'])
    parts.append(section(('Preguntas frecuentes', 'Frequently asked questions'), '<div class="lp-faq">%s</div>' % fq))
    # Otros servicios
    others = [o for o in PAGES if o['slug'] != p['slug']]
    more = ''.join('<a href="/%s/"><b data-en="%s">%s</b><span data-en="%s">%s</span></a>' % (o['slug'], a(o['h1'][1]), o['h1'][0], a(o['lead'][1]), o['lead'][0]) for o in others)
    parts.append(section(('También hago', 'I also do'), '<div class="lp-more">%s</div>' % more))
    # Contacto
    parts.append('''<section class="contact" id="contacto">
    <div class="wrap">
      <h2 data-en="Have a project in mind?">¿Tienes un proyecto en mente?</h2>
      <p data-en="Tell me what you need and I'll reply with a proposal, no obligation. I reply within 48 hours.">Cuéntame qué necesitas y te respondo con una propuesta, sin compromiso. Respondo en menos de 48 horas.</p>
      <div class="contact-alt">
        <div class="alt-btns">
          <a class="btn solid" href="%(wa)s" target="_blank" rel="noopener" data-umami-event="Clic WhatsApp (página servicio)" aria-label="Escríbeme por WhatsApp" data-en-aria-label="Message me on WhatsApp">WhatsApp</a>
          <a class="btn" href="tel:%(tel)s" data-umami-event="Clic Teléfono (página servicio)" aria-label="Llamar al +34 639 762 752" data-en-aria-label="Call +34 639 762 752">+34 639 762 752</a>
          <a class="btn" href="/#contacto" data-umami-event="Clic formulario (página servicio)" data-en="Write via the form">Escribir por el formulario</a>
        </div>
      </div>
    </div>
  </section>''' % {'wa': WA, 'tel': TEL})

    meta_en = json.dumps({'title': p['title_en'], 'desc': p['desc_en']}, ensure_ascii=False)
    doc = '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<!-- Página de servicio, pensada para que Google te muestre en búsquedas como "%(kw)s".
     Se genera con herramientas/crear_paginas_servicio.py (si la cambias a mano, cambia también ese archivo). -->
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="author" content="Alex Suárez">
<meta name="robots" content="index, follow, max-image-preview:large, max-video-preview:-1">
<link rel="canonical" href="%(url)s">
<meta name="theme-color" content="#0e1113">
<link rel="icon" href="%(fav)s">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Alex Suárez">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta property="og:image" content="%(site)s%(img)s">
<meta name="twitter:card" content="summary_large_image">
%(ld)s
<link rel="preload" href="/fonts/albert-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" as="image" href="%(img)s" fetchpriority="high">
<link rel="stylesheet" href="/paginas.css?v=%(ver)s">
%(umami)s
</head>
<body class="lp">

%(header)s

<main>
  %(body)s
</main>

%(footer)s

<dialog class="lp-viewer" id="lp-viewer" aria-label="Visor" data-en-aria-label="Viewer">
  <div class="bar2"><span class="mono" id="lp-info"></span><button class="btn sm" type="button" id="lp-close" data-en="Close ×">Cerrar ×</button></div>
  <div class="stage" id="lp-stage"></div>
</dialog>

%(script)s
</body>
</html>
''' % {'kw': p['h1'][0].lower(), 'title': a(p['title_es']), 'desc': a(p['desc_es']), 'url': url, 'fav': FAVICON, 'site': SITE,
       'img': h['src'], 'ld': jsonld(p), 'ver': TODAY.replace('-', ''), 'umami': UMAMI, 'header': header(),
       'body': '\n\n  '.join(parts), 'footer': footer(p['slug']), 'script': SCRIPT % {'meta_en': meta_en}}
    d = os.path.join(REPO, p['slug']); os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(doc)
    return url

# ---------- CSS compartido ----------
src = io.open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
css = src[src.index('<style>') + 7: src.index('</style>')]
css = css.replace('url("fonts/', 'url("/fonts/')
head = '/* paginas.css: diseño de las páginas de servicio. La primera parte es una COPIA del CSS de index.html (mismo diseño);\n   se regenera con herramientas/crear_paginas_servicio.py. No la edites a mano: cambia index.html y vuelve a generarla. */\n'
io.open(os.path.join(REPO, 'paginas.css'), 'w', encoding='utf-8').write(head + css + CSS_EXTRA)

urls = [build_page(p) for p in PAGES]
print('\n'.join(urls))

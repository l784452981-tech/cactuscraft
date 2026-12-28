import re
h=open("index.html").read()
h=h.replace('.card .thumb[data-pack="cozy-winter-coloring-pages"]{background:transparent}',
 '.card .thumb[data-pack="cozy-winter-coloring-pages"],.card .thumb[data-pack="cozy-spring-coloring-pages"]{background:transparent}')
h=h.replace('.card .thumb[data-pack="cozy-winter-coloring-pages"] img{background:transparent;object-fit:cover}',
 '.card .thumb[data-pack="cozy-winter-coloring-pages"] img,.card .thumb[data-pack="cozy-spring-coloring-pages"] img{background:transparent;object-fit:cover}')
h,n=re.subn(r'<article class="card"[^>]*data-name="spring garden holidays">.*?</article>\s*','',h,flags=re.S); assert n==1,n
card='<article class="card" data-series="seasonal" data-category="seasonal" data-sub="spring" data-name="cozy spring coloring pages"><a class="thumb" data-pack="cozy-spring-coloring-pages" href="/cozy-spring-coloring-pages/" aria-label="View Cozy Spring pages"><img src="cozy-spring-coloring-pages/images/cozy-spring-coloring-pages-cover.webp" alt="Cute bunny flying a colorful kite in a spring garden" width="800" height="1132" loading="lazy" decoding="async"></a><h2><a href="/cozy-spring-coloring-pages/" style="color:inherit;font-size:inherit">Cozy Spring</a></h2><p class="view" data-page-count></p><a href="https://cactuscraft.art/cozy-spring-coloring-pages/Cozy-Spring-A4.pdf" data-pack-name="Cozy Spring">Free PDF Download</a></article> '
i=h.index('<article class="card" data-series="everyday" data-category="everyday" data-sub="daily-life" data-name="cozy winter')
h=h[:i]+card+h[i:]
h=h.replace('"name":"Spring Garden Coloring Pages","url":"https://cactuscraft.art/spring-coloring-pages/"',
 '"name":"Cozy Spring Coloring Pages","url":"https://cactuscraft.art/cozy-spring-coloring-pages/"')
h2=re.sub(r'"spring":\{"title":"Spring Garden".*?\]\},','',h,flags=re.S); print("packs spring removed",h2!=h); h=h2
h=h.replace('"spring": "/spring-coloring-pages/", ','')
open("index.html","w").write(h)
print("index articles",h.count('<article'),"old spring refs",h.count('/spring-coloring-pages/'),"cozy-spring",h.count('cozy-spring-coloring-pages'))
s=open("sitemap.xml").read()
s=re.sub(r'<url><loc>https://cactuscraft\.art/spring-coloring-pages/</loc>.*?</url>\n','',s)
s=s.replace('</urlset>','  <url>\n    <loc>https://cactuscraft.art/cozy-spring-coloring-pages/</loc>\n    <lastmod>2026-12-28</lastmod>\n  </url>\n</urlset>')
open("sitemap.xml","w").write(s); print("sitemap loc",s.count('<loc>'))
im=open("image-sitemap.xml").read()
im2=re.sub(r'  <url>\n    <loc>https://cactuscraft\.art/spring-coloring-pages/</loc>.*?\n  </url>\n','',im,flags=re.S); print("img old removed",im2!=im); im=im2
imgs=["cozy-spring-coloring-pages-cover.webp","bunny-kite-coloring-page.webp","bear-bicycle-coloring-page.webp","bear-spring-picnic-coloring-page.webp","spring-cottage-coloring-page.webp","fox-butterflies-coloring-page.webp"]
block='  <url>\n    <loc>https://cactuscraft.art/cozy-spring-coloring-pages/</loc>\n'+''.join(f'    <image:image><image:loc>https://cactuscraft.art/cozy-spring-coloring-pages/images/{x}</image:loc></image:image>\n' for x in imgs)+'  </url>\n'
im=im.replace('</urlset>',block+'</urlset>')
open("image-sitemap.xml","w").write(im); print("image cozy-spring",im.count('cozy-spring-coloring-pages'),"old",im.count('art/spring-coloring'))

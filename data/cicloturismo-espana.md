---
title: Mapa de marchas cicloturistas de España
season: 2027
description: Fuente estructurada para alimentar las cards y filtros de la página de Cicloturismo.
---

# Mapa de marchas cicloturistas de España

Este documento es la fuente de datos de la página de Cicloturismo. Se irá ampliando y verificando progresivamente. Los datos no presentes en el documento de origen se dejan como **Pendiente**; no se deben inventar.

## Estructura fija de cada marcha (card)

Cada evento debe mantener estos campos:

- **nombre**: nombre oficial de la marcha.
- **fecha**: fecha o rango de fechas; conservar "Pendiente" si no está confirmada.
- **mes**: número del mes (1-12); `null` cuando la fecha no esté confirmada.
- **localidad**: municipio o zona de celebración.
- **comunidad_autonoma**: comunidad autónoma para el filtro.
- **tipo**: modalidad/tipo de evento.
- **recorridos**: lista de uno o varios recorridos; cada recorrido incluye `nombre` (opcional), `distancia_km` y `desnivel_m`. Si no se conoce, indicar `Pendiente`; no convertir una distancia sin desnivel en un desnivel estimado.
- **precio_inscripcion**: precio o rango de precios; `Pendiente` si no consta.
- **enlace_inscripcion**: URL directa de inscripción; `Pendiente` si no consta.
- **enlace_perfil**: URL del perfil social oficial; `Pendiente` si no consta.
- **enlace_web**: web oficial o página de información disponible en la fuente.
- **estado_fecha**: `Confirmada` o `Pendiente` según el documento de origen.

### Plantilla de card (referencia)

```yaml
- nombre: "Nombre de la marcha"
  fecha: "DD mes"
  mes: 1
  localidad: "Localidad"
  comunidad_autonoma: "Comunidad"
  tipo: "Gran Fondo / Cicloturista / ..."
  recorridos:
    - nombre: "Recorrido largo"
      distancia_km: 150
      desnivel_m: 2500
    - nombre: "Recorrido corto"
      distancia_km: 90
      desnivel_m: Pendiente
  precio_inscripcion: "Pendiente"
  enlace_inscripcion: "Pendiente"
  enlace_perfil: "Pendiente"
  enlace_web: "https://..."
  estado_fecha: "Confirmada"
```

## Datos iniciales extraídos del archivo aportado

Los enlaces disponibles en el archivo de origen se conservan como `enlace_web`. No se consideran enlaces de inscripción salvo que el origen los identifique expresamente como tales. Los recorridos que solo incluyen distancia mantienen el desnivel como pendiente.

| Fecha | Marcha | Localidad | Comunidad autónoma | Tipo | Recorrido(s) / desnivel | Estado fecha | Web disponible |
|---|---|---|---|---|---|---|---|
| 13-14 febrero | EPIC Gran Canaria | Gran Canaria | Canarias | Etapas / sectores cronometrados | 112 km / 75 km | Confirmada | https://epicgrancanaria.com/ |
| 13 febrero | Gran Fondo Jaén Paraíso Interior | Úbeda, Jaén | Andalucía | Gran Fondo | 118 km · 1640 m+ | Confirmada | https://clasicajaen.com/recorrido-gran-fondo-jaen-paraiso-interior-2027/ |
| 14 marzo | Occident Bilbao-Bilbao | Bilbao | País Vasco | Cicloturista | 85 km / 115 km / 125 km | Confirmada | https://www.bilbaobilbao.com/ |
| 14 marzo | The Millars UCI Gran Fondo World Series | Castellón de la Plana | Comunitat Valenciana | Gran Fondo UCI | 157 km · 2200 m+ | Confirmada | https://www.millarsgranfondo.com/ |
| 20 marzo | Gran Fondo Lloret Costa Brava | Lloret de Mar, Girona | Cataluña | Gran Fondo | 160 km / 90 km | Confirmada | https://www.granfondo360.com/lloret |
| 20 marzo | Terra de Bandolers | Alcover, Tarragona | Cataluña | Cicloturista | Pendiente | Confirmada | https://web.rockthesport.com/es/event/2-marxa-cicloturista-terra-de-bandolers |
| 4 abril | CharRoad | Vecinos, Salamanca | Castilla y León | Cicloturista | 120 km · 1600 m+ | Confirmada | https://charroad.es/ |
| 10-11 abril | Desafío La Titánica | Gran Canaria | Canarias | Cicloturista por etapas | 62,5 km | Confirmada | https://desafiolatitanica.es/ |
| 17 abril | Gran Fondo Calella | Calella, Barcelona | Cataluña | Gran Fondo | 140 km / 102 km / 82 km | Confirmada | https://www.granfondo360.com/calella |
| 17 abril | Gran Fondo Sierra de Albacete | Riópar, Albacete | Castilla-La Mancha | Gran Fondo | 165 km / 119 km | Confirmada | https://gfsierradealbacete.com/ |
| 17 abril | La Legendaria Gran Fondo Ontinyent | Ontinyent, Valencia | Comunitat Valenciana | Gran Fondo | 180,6 km / 179,7 km / 123 km | Confirmada | https://www.legendariagranfondo.com/es/la-prueba |
| 24 abril | Donostia-Baiona-Donostia | Donostia | País Vasco | Cicloturista | 122 km / 82 km | Confirmada | https://donostiabaionadonostia.com/es |
| 24 abril | Mallorca 312 OK Mobility | Platja de Muro, Mallorca | Islas Baleares | Cicloturista | 312 km / 226 km / 167 km | Confirmada | https://mallorca312.com/es/ |
| 25 abril | Mussara Salou Costa Daurada | Salou, Tarragona | Cataluña | Cicloturista | Pendiente | Confirmada | https://web.rockthesport.com/es/event/mussara-salou-costa-daurada-2027 |
| 7-8 mayo | Gran Fondo Internacional València | València | Comunitat Valenciana | Gran Fondo | Pendiente | Confirmada | https://www.marchaciudadvalencia.es/ |
| 8 mayo | Madrid 7 Picos by Decathlon | Buitrago del Lozoya | Comunidad de Madrid | Cicloturista | Pendiente | Confirmada | https://web.rockthesport.com/es/event/madrid-7-picos-by-decathlon-2027 |
| 15 mayo | Sierra Nevada Límite Gran Fondo | Granada | Andalucía | Gran Fondo | 119 km · 3319 m+ | Confirmada | https://sierranevadalimite.com/ |
| 16 mayo | Sierras de Moratalla | Moratalla | Región de Murcia | Gran Fondo / Medio Fondo | 162 km / 122 km | Confirmada | https://clubciclistamoratalla.com/sierras-de-moratalla-2027/ |
| 29 mayo | Cicloturista La Cubilla | Pola de Lena | Asturias | Cicloturista | Pendiente | Confirmada | https://cicloturistalacubilla.es/ |
| 29 mayo | Aitana Tour | Callosa d’en Sarrià, Alicante | Comunitat Valenciana | Gran Fondo | 165 km / 100 km | Confirmada | https://www.aitanatour.com/ |
| 5 junio | Desafío Lagos de Covadonga | Cangas de Onís | Asturias | Gran Fondo / Medio Fondo | 111 km / 99 km | Confirmada | https://www.desafiolagosdecovadonga.com/es |
| 6 junio | Sierra Norte Pueblos con Vida | Buitrago del Lozoya | Comunidad de Madrid | Cicloturista | 143 km / 85 km | Confirmada | https://marchasierranorte.com/ |
| 12 junio | Irati Xtrem | Otsagabia | Navarra | No competitiva | Pendiente | Confirmada | https://www.iratixtrem.com/es/producto.php?id=5 |
| 12 junio | Gran Fondo Pirineus | Camprodon, Girona | Cataluña | Gran Fondo | 144 km / 122 km / 78 km | Confirmada | https://www.granfondo360.com/camprodon |
| 19 junio | Ibercaja Quebrantahuesos by TotalEnergies | Sabiñánigo, Huesca | Aragón | Gran Fondo | Pendiente | Confirmada | https://www.quebrantahuesos.com/ |
| 18 julio | Marcha Cicloturista Sotosalbos – Memorial Nico Abad | Sotosalbos, Segovia | Castilla y León | Cicloturista | 133 km · 2325 m+ | Confirmada | https://www.sotosalbos.com/ |
| 18 septiembre | TotalEnergies Gran Fondo Alberto Contador | Oliva Nova, Valencia | Comunitat Valenciana | Gran Fondo | Pendiente | Confirmada | https://granfondoalbertocontador.com/ |
| 2–3 octubre | L’Étape Lanzarote by Tour de France | Lanzarote | Canarias | Marcha no competitiva con tramos cronometrados | 116 km / 72 km | Confirmada | https://lanzarote.letapeseries.com/ |
| 19 junio | Treparriscos Medio Fondo | Sabiñánigo, Huesca | Aragón | Medio Fondo | 85 km | Confirmada | https://www.quebrantahuesos.com/ |
| 24 julio | La Indurain | Villava / Atarrabia | Navarra | Cicloturista | 180 km / 100 km / 65 km | Confirmada | https://laindurain.com/ |
| 8 mayo | La Cantabrona | Polanco | Cantabria | Gran Fondo / Medio Fondo | 170 km · 3394 m+ | Confirmada | https://lacantabrona.com/ |
| Pendiente | Castro-Castro | Castro Urdiales | Cantabria | Ciclodeportiva no competitiva | Pendiente | Pendiente | https://cccastro.com/marcha-cicloturista-castro-castro |
| Pendiente | Ebro Gold Ride | Miranda de Ebro, Burgos | Castilla y León | Cicloturista | Pendiente | Pendiente | https://web.rockthesport.com/es/event/ebrogoldride26 |
| Pendiente | Marcha Cicloturista Bedelalsa Sierra de Béjar | Béjar, Salamanca | Castilla y León | Cicloturista | Pendiente | Pendiente | https://runedia.mundodeportivo.com/carrera/marcha-cicloturista-bedelalsa-sierra-de-bejar-2026/202626094/ |
| Pendiente | La Perico – Marcha Pedro Delgado | Segovia | Castilla y León | Ciclodeportiva | Pendiente | Pendiente | https://pedrodelgado.com/la-perico |
| 8 mayo | La Remences · Energy Tools | Sant Esteve d’en Bas, Girona | Cataluña | No competitiva | 175 km · 2600 m+ / 100 km · 1280 m+ | Confirmada | https://laremences.cat/es/ |
| Pendiente | 3 Nacions by BWT | Puigcerdà, Girona | Cataluña | Cicloturista | Pendiente | Pendiente | https://3nacions.com/es/ |
| Pendiente | Montsec-Montsec | Balaguer, Lleida | Cataluña | Cicloturista | Pendiente | Pendiente | https://montsec-montsec.com/ |
| Pendiente | Marxa Jufré Riuprimer | Santa Eulàlia de Riuprimer, Barcelona | Cataluña | Cicloturismo / ocio | Pendiente | Pendiente | https://jufrecycling.com/marxa-jufre-riuprimer/ |
| Pendiente | Specialized Cadí Challenge | Bellver de Cerdanya, Lleida | Cataluña | Cicloturismo / ocio | Pendiente | Pendiente | http://www.cadichallenge.com/ |
| Pendiente | Vielha Cycling Tour | Vielha, Lleida | Cataluña | Cicloturista | Pendiente | Pendiente | https://www.vielhacyclingtour.es/ |
| 3 julio | Alpinum Cerdanya Cycle Ride | Alp, Girona | Cataluña | Cicloturista | 178 km / 133 km / 85 km | Confirmada | https://www.alpinum-ride.cc/ |
| Pendiente | Ciclobrava | Girona | Cataluña | No competitiva | Pendiente | Pendiente | https://www.laciclobrava.com/ |
| 24 abril | Mediterranean Epic Gran Fondo | Oropesa del Mar, Castellón | Comunitat Valenciana | No competitiva / Ciclismo para Todos | 198 km / 160 km / 110 km | Confirmada | https://mediterraneanepic.com/ |
| Pendiente | Gran Fondo Ézaro | Ézaro, A Coruña | Galicia | Gran Fondo | Pendiente | Pendiente | https://www.granfondoezaro.com/ |
| Pendiente | Costa del Sol Gran Fondo | Estepona, Málaga | Andalucía | Gran Fondo | Pendiente | Pendiente | https://costadelsolgranfondo.com/ |
| Pendiente | La Indomable – Sierras de la Alpujarra | Berja, Almería | Andalucía | Cicloturista | Pendiente | Pendiente | https://www.cruzandolameta.es/clasificaciones/v2/marcha-cicloturista-sierras-de-la-alpujarra-la-indomable-2026---2592/ |
| Pendiente | Cicloturista La Rioja | Logroño | La Rioja | Cicloturista | Pendiente | Pendiente | https://cicloturismolarioja.com/ |
| Pendiente | La Transcantábrica | Mataporquera / Reinosa | Cantabria | Gran Fondo | Pendiente | Pendiente | https://latranscantabrica.es/ |
| Pendiente | Cangas de Onís Asturias Challenge | Cangas de Onís | Asturias | Finisher + sectores cronometrados | Pendiente | Pendiente | https://asturiaschallenge.es/ |
| Pendiente | Pravia Asturias Challenge | Pravia | Asturias | Finisher + sectores cronometrados | Pendiente | Pendiente | https://asturiaschallenge.es/ |
| Pendiente | Somiedo Asturias Challenge | Somiedo | Asturias | Finisher + sectores cronometrados | Pendiente | Pendiente | https://asturiaschallenge.es/somiedo-asturiaschallenge/ |
| Pendiente | Aller Asturias Challenge | Aller | Asturias | Finisher + sectores cronometrados | Pendiente | Pendiente | https://asturiaschallenge.es/ |
| Pendiente | Mussara Comunidad de Madrid | Comunidad de Madrid | Comunidad de Madrid | Cicloturista | Pendiente | Pendiente | https://mussaracycling.com/ |
| Pendiente | Baztan Race | Bayona – Pamplona | Navarra / País Vasco francés | Sectores cronometrados | Pendiente | Pendiente | https://baztan-race.com/es/ |
| Pendiente | La Vuelta Desafío Granada | Granada | Andalucía | Ciclodeportiva | Pendiente | Pendiente | https://www.lavuelta.es/es/ |
| Pendiente | Vuelta al Teide | Tenerife | Canarias | Gran Fondo | Pendiente | Pendiente | https://vteide.com/ |
| Pendiente | Gran Fondo Pico de las Nieves | Gran Canaria | Canarias | Ciclodeportiva UCI | Pendiente | Pendiente | https://picodelasnieves.com/ |
| Pendiente | Gran Canaria Bike Week | Gran Canaria | Canarias | Cicloturista / turística | Pendiente | Pendiente | https://grancanariabikeweek.es/ |
| Pendiente | Marcha Cicloturista Virgen de la Cuevita | Gran Canaria | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| Pendiente | Marcha Cicloturista Solidaria El Pino | Las Palmas de Gran Canaria – Teror | Canarias | Cicloturista solidaria | Pendiente | Pendiente | https://teror.es/la-12a-marcha-cicloturista-solidaria-el-pino-llega-a-teror-el-proximo-sabado-19-de-septiembre/ |
| Pendiente | Cicloturista Loro Parque – Siam Park | Tenerife | Canarias | No competitiva | Pendiente | Pendiente | https://www.loroparque.com/ |
| Pendiente | Challenge Bike Tour | Canarias | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| Pendiente | Tour de la Ilusión | Canarias | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| Pendiente | Cicloturista Benéfica Daute – Los Silos | Tenerife | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| Pendiente | Ciclo Isla de La Gomera | La Gomera | Canarias | Cicloturista | Pendiente | Pendiente | https://sansebastiangomera.org/noticias/ |
| Pendiente | Vuelta La Palma | La Palma | Canarias | Ciclodeportiva UCI | Pendiente | Pendiente | https://vlapalma.com/ |
| Pendiente | Salmor Bike | El Hierro | Canarias | No competitiva | Pendiente | Pendiente | https://www.salmorbike.com/ |
| Pendiente | Cicloturista Chindia | Fuerteventura | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| Pendiente | Desafío Costa Adeje Bike Experience | Tenerife | Canarias | Cicloturista | Pendiente | Pendiente | https://ciclismocanario.es/ |
| 11 abril | Gran Fondo Alé Cycling Gandia | Gandía, Valencia | Comunitat Valenciana | Gran Fondo | 132 km · 1500 m+ | Confirmada | https://ccescapada.com/ |
| 11 abril | Itzulia Basque Challenge | Bergara, Gipuzkoa | País Vasco | Cicloturista | 153 km · 3825 m+ / 82 km · 2120 m+ | Confirmada | https://itzuliabasquechallenge.com/ |
| 25 abril | Ourense Strade Termal | Lobios, Ourense | Galicia | Cicloturista | 115 km / 80 km | Confirmada | https://www.ourensestradetermal.com/ |
| 15 mayo | Desafío 10 Picos Sierra de Espadán | Onda, Castellón | Comunitat Valenciana | Cicloturista | 134 km / 65 km | Confirmada | https://demarragevalencia.com/ |
| 5 junio | Marcha 3 Naciones by BWT | Puigcerdà, Girona | Cataluña | Cicloturista | 140 km · 2100 m+ | Confirmada | https://3nacions.com/ |
| 27 junio | La Perico by TotalEnergies | Segovia | Castilla y León | Ciclodeportiva | 164 km / 119 km | Confirmada | https://pedrodelgado.com/la-perico |
| 3 julio | Alpinum TotalEnergies | Alp, Girona | Cataluña | Cicloturista | 178 km / 133 km / 85 km | Confirmada | https://www.alpinum-ride.cc/ |
| 4 septiembre | Larra-Larrau | Isaba, Navarra | Navarra | Cicloturista | 146 km / 100 km / 60 km | Confirmada | https://larralarrau.com/ |
| 19 septiembre | Ribeira Sacra Cycling Road | Luintra, Ourense | Galicia | Cicloturista | 120 km / 75 km | Confirmada | https://www.aribeirasacra.com/ |
## Reglas para mantener el mapa

1. Una marcha por registro/card; si tiene varios recorridos, todos van dentro de `recorridos`.
2. El filtro de comunidad autónoma usa el campo `comunidad_autonoma`; los eventos que crucen territorios deben conservar la denominación de origen y revisarse antes de asignar un filtro único.
3. El filtro de mes usa `mes`. Las fechas pendientes no aparecen al filtrar un mes hasta que se confirme su fecha.
4. Precio, enlace de inscripción y perfil social son campos independientes de la web oficial. No reutilizar automáticamente la web como enlace de inscripción o perfil.
5. Mantener `Pendiente` cuando falten datos y completar solo con información verificada.
6. La página debe poder representar más de un recorrido por evento y mostrar distancia y desnivel de cada uno.

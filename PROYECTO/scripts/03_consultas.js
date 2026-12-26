// Consultas del proyecto en mongosh (solo lectura). Cada bloque indica la pregunta del proyecto que responde.
// Formas de consulta tomadas de PROYECTO/consultas/ejecutar_consultas.py, geoespacial/04_consultas_espaciales.py
// y busqueda/01_busqueda_texto.py.
// Uso (raíz del repo):  mongosh "<MONGODB_URI>" --file PROYECTO/scripts/03_consultas.js

const bd = db.getSiblingDB("proyecto_gto");
const R_TIERRA_M = 6378100.0;                 // esfera de MongoDB
const LEON = [-101.6827, 21.1221];            // punto de referencia (León)
const CELAYA = [-100.8157, 20.5235];
const IRAPUATO = [-101.3563, 20.6767];
const titulo = t => print("\n=== " + t + " ===");

// ---- Consulta A: ranking de manzanas con mayor inasistencia preescolar (León) ----
titulo("A. Manzanas de León con mayor EDU4_R (POB1 >= 50), 5 primeras");
bd.manzanas.find({ municipio: "020", "variables.EDU4_R": { $gte: 0 }, "variables.POB1": { $gte: 50 } },
                 { _id: 1, "variables.EDU4_R": 1, "variables.POB1": 1 })
  .sort({ "variables.EDU4_R": -1, _id: 1 }).limit(5).forEach(printjson);

// ---- Preguntas 1 y 2: escuelas primarias a 1 km de un punto ($geoWithin con el índice nivel + ubicacion) ----
titulo("B. Escuelas primarias a 1 km (conteo)");
for (const [nombre, p] of [["León", LEON], ["Celaya", CELAYA], ["Irapuato", IRAPUATO]]) {
  const n = bd.escuelas.countDocuments({ nivel: "primaria",
    ubicacion: { $geoWithin: { $centerSphere: [p, 1000 / R_TIERRA_M] } } });
  print("  " + nombre + ": " + n);
}

// ---- Pregunta 2: oferta alrededor de un punto con $near (el índice exige filtrar por nivel) ----
titulo("G1. $near: 5 primarias públicas más cercanas a León, a menos de 1,500 m");
bd.escuelas.find({ nivel: "primaria", sostenimiento: "publico",
                   ubicacion: { $near: { $geometry: { type: "Point", coordinates: LEON }, $maxDistance: 1500 } } },
                 { nombre: 1, sostenimiento: 1 }).limit(5).forEach(printjson);

// ---- Pregunta 2: $geoNear + $group, con la distancia dentro del pipeline ----
titulo("G2. $geoNear + $group: primarias a menos de 1,500 m de León, por sostenimiento");
bd.escuelas.aggregate([
  { $geoNear: { near: { type: "Point", coordinates: LEON }, distanceField: "dist_m", maxDistance: 1500,
                spherical: true, query: { nivel: "primaria" } } },
  { $group: { _id: "$sostenimiento", n: { $sum: 1 }, dist_media_m: { $avg: "$dist_m" }, dist_min_m: { $min: "$dist_m" } } },
  { $sort: { _id: 1 } }
]).forEach(printjson);

// ---- Pregunta 1: brecha de cobertura. Campo cobertura_escolar calculado con $geoNear en 02_calcular_cobertura.py ----
titulo("Cobertura. 5 manzanas de León más lejanas a su primaria más cercana");
bd.manzanas.find({ municipio: "020", "cobertura_escolar.primaria.mas_cercana": { $exists: true } },
                 { "cobertura_escolar.primaria.mas_cercana": 1 })
  .sort({ "cobertura_escolar.primaria.mas_cercana.dist_m": -1, _id: 1 }).limit(5).forEach(printjson);

// ---- Preguntas 1, 2 y 5: manzanas dentro de un círculo y tasa agrupada (G3) ----
titulo("G3. Manzanas a 1 km de un punto en León: conteo, población y tasa de inasistencia de 6 a 11 años (solo datos publicados)");
const tiene = c => ({ $ne: [{ $type: c }, "missing"] });
const ambas = { $and: [tiene("$variables.EDU7"), tiene("$variables.EDU10")] };
bd.manzanas.aggregate([
  { $match: { centroide: { $geoWithin: { $centerSphere: [LEON, 1000 / R_TIERRA_M] } } } },
  { $group: { _id: null, n_manzanas: { $sum: 1 }, pob_total: { $sum: "$variables.POB1" },
              n_completas: { $sum: { $cond: [ambas, 1, 0] } },
              asisten: { $sum: { $cond: [ambas, "$variables.EDU7", 0] } },
              no_asisten: { $sum: { $cond: [ambas, "$variables.EDU10", 0] } } } },
  { $project: { _id: 0, n_manzanas: 1, pob_total: 1, n_completas: 1, asisten: 1, no_asisten: 1,
                tasa_pct: { $round: [{ $multiply: [100, { $divide: ["$no_asisten", { $add: ["$asisten", "$no_asisten"] }] }] }, 2] } } }
]).forEach(printjson);

// ---- Consulta D (pregunta 4): 50 manzanas prioritarias de un municipio por índice de riesgo (se muestran 5) ----
titulo("D. León: manzanas con mayor riesgo.indice (índice de prioridad v1), 5 primeras de las 50");
bd.manzanas.find({ municipio: "020" }, { "riesgo.indice": 1, "riesgo.indice_min": 1, "riesgo.indice_max": 1, "riesgo.version": 1 })
  .sort({ "riesgo.indice": -1, _id: 1 }).limit(5).forEach(printjson);

// ---- Consulta C: manzanas con EDU10 suprimida ----
titulo("C. Manzanas de León con EDU10 suprimida (conteo)");
print("  " + bd.manzanas.countDocuments({ municipio: "020", variables_suprimidas: "EDU10" }));

// ---- Pregunta 5: búsqueda de texto. El texto se normaliza igual que nombre_busqueda ----
// Aproximación de normalizar_consulta (PROYECTO/esquema/normalizar.py): minúsculas, sin acentos, espacio entre letras y dígitos.
const normalizar = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
                         .replace(/([a-z])(\d)/g, "$1 $2").replace(/(\d)([a-z])/g, "$1 $2");
titulo("Texto. Escuelas que coinciden con 'TÉCNICA' (3 primeras por puntuación)");
const q = normalizar("TÉCNICA");
print("  búsqueda normalizada: " + q);
bd.escuelas.find({ $text: { $search: q } }, { nombre: 1, nivel: 1, municipio: 1, score: { $meta: "textScore" } })
  .sort({ score: { $meta: "textScore" }, _id: 1 }).limit(3).forEach(printjson);
titulo("Texto. Frase exacta y exclusión: 'primaria -vespertino' (conteo)");
print("  " + bd.escuelas.countDocuments({ $text: { $search: normalizar("primaria -vespertino") } }));

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS produccion_agricola_clean;

CREATE TABLE produccion_agricola_clean (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cultivo TEXT NOT NULL,
    anio INTEGER NOT NULL,
    provincia TEXT NOT NULL,
    provincia_id INTEGER NOT NULL,
    departamento TEXT NOT NULL,
    superficie_sembrada_ha INTEGER NOT NULL,
    superficie_cosechada_ha INTEGER NOT NULL,
    produccion_tm INTEGER NOT NULL,
    rendimiento_kgxha INTEGER NOT NULL,
    UNIQUE (cultivo, anio, provincia, departamento)
);

CREATE INDEX IF NOT EXISTS idx_pac_anio ON produccion_agricola_clean(anio);
CREATE INDEX IF NOT EXISTS idx_pac_cultivo ON produccion_agricola_clean(cultivo);
CREATE INDEX IF NOT EXISTS idx_pac_provincia ON produccion_agricola_clean(provincia);
CREATE INDEX IF NOT EXISTS idx_pac_departamento ON produccion_agricola_clean(departamento);
CREATE INDEX IF NOT EXISTS idx_pac_provincia_id ON produccion_agricola_clean(provincia_id);

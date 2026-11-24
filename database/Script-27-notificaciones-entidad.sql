-- =====================================================================
-- SIFTC - HU-MO-05 CA2: el push debe abrir la ficha de la entidad.
-- Script-27: guarda la entidad que origino cada aviso en la cola de envios,
-- para enviarla como `data` (idEntidad) en el mensaje FCM.
-- Ejecutar como dueno de los objetos (postgres), despues de Script-25.
--
-- Notas:
--   - Columna NULL: los envios previos y los avisos sin entidad siguen validos.
--   - Si la entidad se elimina, el aviso se conserva (ON DELETE SET NULL).
--   - Idempotente: se puede ejecutar mas de una vez.
-- =====================================================================
BEGIN;

ALTER TABLE seguridad.notificaciones_envios
    ADD COLUMN IF NOT EXISTS id_entidad UUID;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'fk_notificaciones_envios_entidad'
    ) THEN
        ALTER TABLE seguridad.notificaciones_envios
            ADD CONSTRAINT fk_notificaciones_envios_entidad
            FOREIGN KEY (id_entidad) REFERENCES limpia.tbl_entidades (id_entidad)
            ON DELETE SET NULL;
    END IF;
END
$$;

COMMENT ON COLUMN seguridad.notificaciones_envios.id_entidad IS
    'Entidad que origino el aviso; viaja en el push (data.idEntidad) para abrir su ficha en la app.';

COMMIT;

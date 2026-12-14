--
-- PostgreSQL database dump
--


-- Dumped from database version 16.16 (Debian 16.16-1.pgdg13+1)
-- Dumped by pg_dump version 16.16 (Debian 16.16-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: fact_prioridad_lluvias; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_DUR', 'Durán', 'Guayas', '2026-11-20', 33.00, 100.0, 1, 2, 4, 6, 'ALTA', 1);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_MTA', 'Manta', 'Manabí', '2026-11-20', 32.30, 100.0, 1, 2, 4, 6, 'ALTA', 2);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_CUE', 'Cuenca', 'Azuay', '2026-11-20', 23.20, 99.0, 1, 1, 4, 5, 'ALTA', 3);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_STO', 'Santo Domingo', 'Santo Domingo de los Tsáchilas', '2026-11-20', 20.30, 100.0, 1, 1, 4, 5, 'ALTA', 4);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_GYE', 'Guayaquil', 'Guayas', '2026-11-20', 17.10, 100.0, 1, 1, 4, 5, 'ALTA', 5);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_QUI', 'Quito', 'Pichincha', '2026-11-20', 13.40, 97.0, 1, 1, 4, 5, 'ALTA', 6);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_MCH', 'Machala', 'El Oro', '2026-11-20', 12.00, 100.0, 1, 1, 4, 5, 'ALTA', 7);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_LOJ', 'Loja', 'Loja', '2026-11-20', 7.20, 100.0, 1, 0, 4, 4, 'MEDIA', 8);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_ESM', 'Esmeraldas', 'Esmeraldas', '2026-11-20', 3.60, 87.0, 1, 0, 4, 4, 'MEDIA', 9);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_SCR', 'Puerto Baquerizo Moreno', 'Galápagos', '2026-11-20', 6.70, 92.0, 1, 0, 3, 3, 'MEDIA', 10);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_TEN', 'Tena', 'Napo', '2026-11-20', 0.70, 72.0, 1, 0, 2, 2, 'BAJA', 11);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('BASE', 'EC_COC', 'El Coca', 'Orellana', '2026-11-20', 0.10, 24.0, 1, 0, 2, 2, 'BAJA', 12);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_MTA', 'Manta', 'Manabí', '2026-11-20', 75.00, 100.0, 1, 3, 4, 7, 'ALTA', 1);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_DUR', 'Durán', 'Guayas', '2026-11-20', 33.00, 100.0, 1, 2, 4, 6, 'ALTA', 2);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_CUE', 'Cuenca', 'Azuay', '2026-11-20', 23.20, 99.0, 1, 1, 4, 5, 'ALTA', 3);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_STO', 'Santo Domingo', 'Santo Domingo de los Tsáchilas', '2026-11-20', 20.30, 100.0, 1, 1, 4, 5, 'ALTA', 4);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_GYE', 'Guayaquil', 'Guayas', '2026-11-20', 17.10, 100.0, 1, 1, 4, 5, 'ALTA', 5);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_QUI', 'Quito', 'Pichincha', '2026-11-20', 13.40, 97.0, 1, 1, 4, 5, 'ALTA', 6);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_MCH', 'Machala', 'El Oro', '2026-11-20', 12.00, 100.0, 1, 1, 4, 5, 'ALTA', 7);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_LOJ', 'Loja', 'Loja', '2026-11-20', 7.20, 100.0, 1, 0, 4, 4, 'MEDIA', 8);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_ESM', 'Esmeraldas', 'Esmeraldas', '2026-11-20', 3.60, 87.0, 1, 0, 4, 4, 'MEDIA', 9);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_SCR', 'Puerto Baquerizo Moreno', 'Galápagos', '2026-11-20', 6.70, 92.0, 1, 0, 3, 3, 'MEDIA', 10);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_TEN', 'Tena', 'Napo', '2026-11-20', 0.70, 72.0, 1, 0, 2, 2, 'BAJA', 11);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('CAMBIO_LLUVIA', 'EC_COC', 'El Coca', 'Orellana', '2026-11-20', 0.10, 24.0, 1, 0, 2, 2, 'BAJA', 12);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_DUR', 'Durán', 'Guayas', '2026-11-20', 33.00, 100.0, 1, 2, 4, 6, 'ALTA', 1);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_MTA', 'Manta', 'Manabí', '2026-11-20', 32.30, 100.0, 1, 2, 4, 6, 'ALTA', 2);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_CUE', 'Cuenca', 'Azuay', '2026-11-20', 23.20, 99.0, 1, 1, 4, 5, 'ALTA', 3);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_STO', 'Santo Domingo', 'Santo Domingo de los Tsáchilas', '2026-11-20', 20.30, 100.0, 1, 1, 4, 5, 'ALTA', 4);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_GYE', 'Guayaquil', 'Guayas', '2026-11-20', 17.10, 100.0, 1, 1, 4, 5, 'ALTA', 5);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_QUI', 'Quito', 'Pichincha', '2026-11-20', 13.40, 97.0, 1, 1, 4, 5, 'ALTA', 6);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_MCH', 'Machala', 'El Oro', '2026-11-20', 12.00, 100.0, 1, 1, 4, 5, 'ALTA', 7);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_LOJ', 'Loja', 'Loja', '2026-11-20', 7.20, 100.0, 1, 0, 4, 4, 'MEDIA', 8);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_ESM', 'Esmeraldas', 'Esmeraldas', '2026-11-20', 3.60, 87.0, 1, 0, 4, 4, 'MEDIA', 9);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_SCR', 'Puerto Baquerizo Moreno', 'Galápagos', '2026-11-20', 6.70, 92.0, 1, 0, 3, 3, 'MEDIA', 10);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_TEN', 'Tena', 'Napo', '2026-11-20', 0.70, 72.0, 1, 0, 2, 2, 'BAJA', 11);
INSERT INTO public.fact_prioridad_lluvias (escenario_id, localidad_id, localidad, provincia, fecha_evaluacion, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion) VALUES ('DUPLICADO_HTML', 'EC_COC', 'El Coca', 'Orellana', '2026-11-20', 0.10, 24.0, 1, 0, 2, 2, 'BAJA', 12);


--
-- PostgreSQL database dump complete
--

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: fact_prioridad_lluvias; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fact_prioridad_lluvias (
    escenario_id character varying(30) NOT NULL,
    localidad_id character varying(20) NOT NULL,
    localidad character varying(120) NOT NULL,
    provincia character varying(120) NOT NULL,
    fecha_evaluacion date NOT NULL,
    lluvia_24h_mm numeric(10,2),
    prob_max_pct numeric(5,1),
    n_alertas integer,
    pts_lluvia integer,
    pts_alerta integer,
    ipm integer,
    clasificacion character varying(10),
    posicion integer
);


--
-- Name: fact_prioridad_lluvias fact_prioridad_lluvias_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fact_prioridad_lluvias
    ADD CONSTRAINT fact_prioridad_lluvias_pkey PRIMARY KEY (escenario_id, localidad_id);


--
-- PostgreSQL database dump complete
--

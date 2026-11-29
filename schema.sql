
CREATE TABLE IF NOT EXISTS public.produtos (
	id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	nome varchar(120) NOT NULL CHECK (btrim(nome) <> ''),
	quantidade numeric(12, 3) NOT NULL DEFAULT 1 CHECK (quantidade > 0),
	unidade varchar(3) CHECK (unidade IN ('und', 'kg', 'lt', 'pct')),
	preco numeric(12, 2) CHECK (preco >= 0),
	criado_em timestamptz NOT NULL DEFAULT now(),
	data_compra date
);
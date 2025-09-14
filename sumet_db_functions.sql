
-- LEER IDs
-- devuelve el id del tecnico cuyo username se pasa por parametro
create or replace function fn_read_technician_id(un character varying)
	returns table(
		tid integer
	) as
	$$
	begin
		return query select tch.tech_id 
			from public.technician as tch
			where tch.username = un;
	end;
	$$ language plpgsql;

select * from fn_read_technician_id('postgres')

-- devuelve el id del ultimo informe registrado
create or replace function fn_last_report_id()
	returns table(
		rep_id integer
	) as
	$$
	begin
		return query select max(report_id) from public.report;
	end;
	$$ language plpgsql;

-- devuelve el id de la ultima imagen registrada
create or replace function fn_last_image_id()
	returns table(
		img_id integer
	) as
	$$
	begin
		return query select max(image_id) from public.image;
	end;
	$$ language plpgsql;
	
-- LISTAR REGISTROS
-- devuelve todos los registros de informes ordenados por fecha de creacion descendentemente
create or replace function fn_read_reports()
	returns table(
		rep_id integer,
		rep_date timestamp without time zone,
		tech_name text,
		imgs_count bigint
	) as
	$$
	begin
		return query select rp.report_id, rp.report_datetime, tch.name, count(img.image_id)
			from public.technician as tch 
				inner join public.report as rp on tch.tech_id = rp.report_tech_id
				left join public.image as img on rp.report_id = img.image_report_id
			group by rp.report_id, rp.report_datetime, tch.name
			order by rp.report_datetime;
	end;
	$$ language plpgsql;
	
-- devuelve todos los registros de imagenes analizadas en un informe especifico
create or replace function fn_read_images_of(rp_id integer)
	returns table(
		img_id integer,
		img_name text,
		img_size integer[],
		img_origin text,
		img_edition text,
		img_grains bigint
	) as
	$$
	begin
		return query select img.image_id, img.name, img.size, img.image, img.last_edition, count(gr.grain_id)
			from public.image as img
				left join public.taggedgrain as gr on img.image_id = gr.grain_image_id
			where img.image_report_id = rp_id
			group by img.image_id, img.name, img.image, img.last_edition;
	end;
	$$ language plpgsql;

-- devuelve todos los registros de granos de una imagen analizada especifica
create or replace function fn_read_grains_of(img_id integer)
	returns table(
		gr_id integer,
		gr_tagname character varying(30),
		gr_size integer
	) as
	$$
	begin
		return query select gr.grain_id, gr.tag_name, gr.grain_size
			from public.taggedgrain as gr
			where gr.grain_image_id = img_id;
	end;
	$$ language plpgsql;
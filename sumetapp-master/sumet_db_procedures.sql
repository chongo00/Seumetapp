-- CREAR REGISTROS
-- crea un nuevo registro de informe
create or replace procedure pr_create_report() as
	$$
	declare techid integer;
	begin
		select tch.tech_id into techid
			from public.technician as tch
			where tch.username = CURRENT_USER;
		insert into public.report (report_datetime, report_tech_id)
			values (CURRENT_TIMESTAMP, techid);
	end;
	$$ language plpgsql;
	
-- crea un nuevo registro de imagen a partir de los datos dados
create or replace procedure pr_create_image(
		nm in text,
		ext in character varying,
		sz in integer[],
		hist in integer[],
		imgrepid in integer,
		img in text
	) as
	$$
	begin
		insert into public.image(name, extension, size, histogram, image_report_id, image)
			values(nm, ext, sz, hist, imgrepid, img);
	end;
	$$ language plpgsql;

-- crea un nuevo registro de grano etiquetado a partir de los datos dados
create or replace procedure pr_create_taggedgrain(
		tagnm in character varying,
		grainsz in integer,
		mpath in path,
		grainimgid in integer
	) as
	$$
	begin
		insert into public.taggedgrain(tag_name, grain_size, mask_path, grain_image_id)
			values(tagnm, grainsz, mpath, grainimgid);
	end;
	$$ language plpgsql;
	
-- ELIMINAR REGISTROS
create or replace procedure pr_delete_report(
		rp_id integer
	) as
	$$
	begin
		delete from public.report
			where report_id = rp_id;
	end;
	$$ language plpgsql;
	
	
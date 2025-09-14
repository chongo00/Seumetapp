-- ACCIONES SOBRE TABLA INFORMES
-- antes de eliminar un informe
create or replace function trfn_on_delete_report_before()
	returns trigger as
	$$
	declare tch_username character varying(15);
	begin
		select tch.username into tch_username
			from public.technician as tch
			where tech_id = old.report_tech_id;
		if(CURRENT_USER != tch_username and CURRENT_USER != 'postgres') then
			raise exception 'Delete not allowed for this user';
		end if;
		delete from public.image
			where image_report_id = old.report_id;
		return old;
	end;
	$$ language plpgsql;

create or replace trigger tr_on_delete_report_before
	before delete on public.report
	for each row
	execute procedure trfn_on_delete_report_before();
	
-- antes de eliminar una imagen
create or replace function trfn_on_delete_image_before()
	returns trigger as
	$$
	begin
		delete from public.taggedgrain
			where grain_image_id = old.image_id;
		return old;
	end;
	$$ language plpgsql;
	
create or replace trigger tr_on_delete_image_before
	before delete on public.image
	for each row
	execute procedure trfn_on_delete_image_before();
-- ACCIONES SOBRE TABLA INFORMES
-- antes de eliminar un informe
create or replace function trfn_on_delete_report_before()
	returns trigger as
	$$
	begin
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
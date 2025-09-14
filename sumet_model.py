import psycopg2 as pg

class SmModel:
    
    def __init__(self, user, password):
        self.db = {
            "dbname": "sumetapp",
            "user": user,
            "pw": password,
            "host": "localhost",
            "port": "5432"
        }
    
    def login(self):
        conn = None
        try:
            conn = pg.connect(
                dbname=self.db["dbname"],
                user=self.db["user"],
                password=self.db["pw"],
                host=self.db["host"],
                port=self.db["port"]
            )
        except Exception as ex:
            raise ex
        finally:
            if conn is not None:
                conn.close()
        
    def connection(self):
        return pg.connect(
            dbname=self.db["dbname"],
            user=self.db["user"],
            password=self.db["pw"],
            host=self.db["host"],
            port=self.db["port"]
        )
  
class SmReportModel(SmModel):

    def create(self):
        """Crea un nuevo registro de informe en la BD y devuelve su id.
        """
        conn = self.connection()
        cursor = conn.cursor()
        report_id = -1
        try:
            cursor.execute(f"call pr_create_report('{self.db['user']}')")
            cursor.execute(f"select fn_last_report_id()")
            report_id = cursor.fetchone()[0]
            conn.commit()
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()
        return report_id
    
    def read(self):
        """Lee todos los registros de informes.
        > formato de tupla devuelta: (
            id de informe, 
            fecha de creacion, 
            tecnico creador, 
            cantidad de imagenes analizadas
            )
        """
        conn = self.connection()
        cursor = conn.cursor()
        reports = None
        try:
            cursor.execute("select * from fn_read_reports()")
            rows = cursor.fetchall()
            cols = [col[0] for col in cursor.description]
            reports = [dict(zip(cols, row)) for row in rows]
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()
        return reports

    def delete(self, report_id:int):
        """Elimina el registro de informe con el id especificado.
        """
        conn = self.connection()
        cursor = conn.cursor()
        try:
            cursor.execute(f"call pr_delete_report({report_id}, '{self.db['user']}')")
            conn.commit()
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()

class SmImageModel(SmModel):

    def create(self, image:dict):
        """Crea un nuevo registro de imagen con los datos del diccionario dado y devuelve su id.
        """
        conn = self.connection()
        cursor = conn.cursor()
        image_id = -1
        try:
            size = "{"+str(image["size"])[1:-1]+"}"
            histogram = "{"+str(image["histogram"])[1:-1]+"}"
            cursor.execute(
                f"""call pr_create_image(
                    '{image["name"]}', '{image["extension"]}', '{size}',
                    '{histogram}', '{image["image_report_id"]}', '{image["image"]}', '{image["last_edition"]}'
                )"""
            )
            cursor.execute("select fn_last_image_id()")
            image_id = cursor.fetchone()[0]
            conn.commit()
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()
        return image_id
    
    def read_of(self, report_id:int):
        """Lee todos los registros de imagenes de un informe especifico con datos relacionados de otras tablas.
        > formato de tupla devuelta: (
            id de imagen, 
            nombre de imagen, 
            imagen original en base 64,
            imagen de ultima edicion en base 64,
            cantidad de granos etiquetados
            )
        """
        conn = self.connection()
        cursor = conn.cursor()
        images = None
        try:
            cursor.execute(f"select * from fn_read_images_of({report_id})")
            rows = cursor.fetchall()
            cols = [col[0] for col in cursor.description]
            images = [dict(zip(cols, row)) for row in rows]
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()
        return images

class SmTaggedGrainModel(SmModel):

    def create(self, taggedgrain:dict):
        conn = self.connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                f"""call pr_create_taggedgrain(
                    '{taggedgrain["tag_name"]}', '{taggedgrain["grain_size"]}',
                    '({str(taggedgrain["mask_path"])[1:-1]})', '{taggedgrain["grain_image_id"]}'
                )"""
            )
            conn.commit()
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()

    def read_of(self, image_id):
        """Lee todos los registros de granos etiquetados de un imagen especifica.
        > formato de tupla devuelta: (
            id del grano, 
            nombre de la etiqueta, 
            tamaño del grano
            )
        """
        conn = self.connection()
        cursor = conn.cursor()
        grains = None
        try:
            cursor.execute(f"select * from fn_read_grains_of({image_id})")
            rows = cursor.fetchall()
            cols = [col[0] for col in cursor.description]
            grains = [dict(zip(cols, row)) for row in rows]
        except pg.Error as ex:
            raise ex
        finally:
            conn.close()
        return grains
from PIL import Image, ImageDraw
import copy
import io
import base64
import psycopg2 as pg
from sumet_model import SmModel, SmReportModel, SmImageModel, SmTaggedGrainModel

class SmUserController:
    
    def __init__(self, user:str, password:str):

        self.username = user
        self.password = password
    
    def is_registered(self):
        try:
            SmModel(self.username, self.password).login()
        except pg.OperationalError as ex:
            return False
        return True

class SmImageController:

    def __init__(self, name:str, path:str, user:SmUserController):
        """Crea una instancia de la clase de control encargada de manejar el procesamiento de
        toda la información correspondiente a una imagen.
        ---
        - img: Es la imagen cuya información será procesada por este objeto controlador.
        - name: Es el nombre del archivo que contiene la imagen.
        - path: Es la dirección original del archivo que contiene la imagen.
        """

        self.uploads_dir = "assets/uploads"                 # Dirección de subida por defecto de las imagenes exportadas
        self.img = Image.open(path)                         # Imagen controlada
        self.name = name[0:name.rfind(".")]                 # Nombre de la imagen sin extensión
        self.extension = name[name.rfind("."):]             # Extensión de la imagen
        self.path = path                                    # Dirección original del archivo de la imagen
        self.proportion = self.img.width/self.img.height    # Proporción de ancho por alto de la imagen original
        self.draw = ImageDraw.Draw(im=self.img, mode="RGB") # Objeto de dibujo sobre la imagen
        self.draws = [copy.deepcopy(self.img)]              # Lista de ediciones hechas sobre "img". La imagen original se conserva en la primera posición de la lista siempre.
        self.mask_imgs = []                                 # Lista de imagenes con mascaras (polígonos) para conteo de píxeles de granos.
        self.report_results = []
        self.histogram = None                               # Histograma de la imagen original.
        self.gui_width = 0                                  # ancho ocupado por la imagen en GUI
        self.gui_height = 0                                 # altura ocupada por la imagen en GUI
        self.gui_left_margin = 0                            # margen entre el borde izquierdo de la imagen y el borde izquierdo del canvas
        self.gui_top_margin = 0                             # margen entre el borde superior de la imagen y el borde superior del canvas
        self.model = SmImageModel(
            user=user.username,
            password=user.password
        )

    def paint_circle(self, x_canvas:float, y_canvas:float, radius:float, color:str, thickness:int):
        """Dibuja un círculo sobre la imagen usando los valores dados.\n
        ---
        - x_canvas: Es la coordenada x del punto central del círculo en el canvas.
        - y_canvas: Es la coordenada y del punto central del círculo en el canvas.
        - radius: Es el radio del círculo.
        - color: Es el color del círculo.
        - thickness: Es el grosor del trazo usado para dibujar el círculo.
        """

        x = self.xcanvas_to_xreal(x_canvas=x_canvas)
        y = self.ycanvas_to_yreal(y_canvas=y_canvas)
        self.draw.ellipse(
            xy=(x, y, x+radius, y+radius),
            fill=color,
            width=thickness
        )
        self.draws.append(copy.deepcopy(self.img))
    
    def paint_line(self, x1_canvas:float, y1_canvas:float, x2_canvas:float, y2_canvas:float, color:str, thickness:int):
        """Dibuja una línea sobre la imagen usando los valores dados.\n
        ---
        - x1_canvas: Es la coordenada x del punto inicial de la línea.
        - y1_canvas: Es la coordenada y del punto inicial de la línea.
        - x2_canvas: Es la coordenada x del punto final de la línea.
        - y2_canvas: Es la coordenada y del punto final de la línea.
        - color: Es el color de la línea.
        - thickness: Es el grosor del trazo usado para dibujar la línea.
        """

        x1 = self.xcanvas_to_xreal(x_canvas=x1_canvas)
        y1 = self.ycanvas_to_yreal(y_canvas=y1_canvas)
        x2 = self.xcanvas_to_xreal(x_canvas=x2_canvas)
        y2 = self.ycanvas_to_yreal(y_canvas=y2_canvas)
        self.draw.line(
            xy=[(x1,y1), (x2,y2)],
            fill=color,
            width=thickness
        )
        self.draws.append(copy.deepcopy(self.img))
    
    def paint_mask(self, points_canvas:list[tuple], color:str, tag:str):
        """Dibuja una mascara de polígono sobre la imagen usando los valores dados para delimitar y
        etiquetar un área de la misma.\n
        ---
        - points_canvas: Es la lista puntos que representan los vértices del polígono en el canvas de la vista.
        - color: Es el color del polígono.
        - tag: Es el nombre con el que se etiquetará la zona delimitada por el polígono.
        """

        # traduciendo los puntos en el canvas de la vista a puntos en la imagen real
        points = [(self.xcanvas_to_xreal(x_canvas=x_canvas),self.ycanvas_to_yreal(y_canvas=y_canvas)) for x_canvas,y_canvas in points_canvas]
        # pintando en la imagen original
        self.draw.polygon(
            xy=points,
            fill=color
        )
        self.draws.append(copy.deepcopy(self.img))
        # pintando imagen con mascara para analisis posteriores
        bg_color = "#FF0000" if color != "red" else "#00FF00"
        mask_img = Image.new(
            mode="RGB", 
            size=(self.img.width, self.img.height),
            color=bg_color
        )
        ImageDraw.Draw(mask_img).polygon(
            xy=points,
            fill=color
        )
        self.mask_imgs.append((mask_img, color, tag, points))

    def is_edited(self):
        return len(self.draws) > 1

    def undo_edition(self, is_mask:bool=False):
        """Deshace la última edición realizada sobre la imagen.\n
        ---
        - is_mask: Es una bandera indicando cuando la edición que se va a deshacer es 
                    una mascara de polígono.
        """

        if len(self.draws) > 1:
            self.draws.pop()
            self.img = copy.deepcopy(self.draws[-1])
            if is_mask:
                self.mask_imgs.pop()
    
    def clean_editions(self):
        """Elimina todas las ediciones realizadas sobre la imagen.\n
        """

        del self.draws[1:]
        self.mask_imgs.clear()
        self.img = copy.deepcopy(self.draws[0])
    
    def save_crop(self, saving_path:str, x1_canvas:float, y1_canvas:float, x2_canvas:float, y2_canvas:float):
        """Recorta y guarda una zona de la imagen especificada por los parámetros dados
        en la dirección dada. Si es None se guarda en la dirección por defecto.
        """

        x1 = self.xcanvas_to_xreal(x_canvas=x1_canvas)
        y1 = self.ycanvas_to_yreal(y_canvas=y1_canvas)
        x2 = self.xcanvas_to_xreal(x_canvas=x2_canvas)
        y2 = self.ycanvas_to_yreal(y_canvas=y2_canvas)
        croped_img = self.img.crop(box=(x1,y1,x2,y2))
        croped_img.save(
            fp=saving_path if saving_path.endswith((".png",".PNG")) else f"{saving_path}.png",
            format="PNG"
        )
    
    def analize(self):
        """Realiza el análisis de la imagen basándose en los cambios realizados
        sobre ella y devuelve los resultados obtenidos.
        """
        self.report_results.clear()
        for i in range(len(self.mask_imgs)):
            pxls = 0
            mask_color = self.mask_imgs[i][1]
            for px in self.mask_imgs[i][0].getdata():
                if mask_color != "red":
                    if px[0] != 255 or px[1] != 0 or px[2] != 0:
                        pxls += 1
                else:
                    if px[0] != 0 or px[1] != 255 or px[2] != 0:
                        pxls += 1
            self.report_results.append({
                "tag": self.mask_imgs[i][2],
                "color": self.mask_imgs[i][1],
                "path": self.mask_imgs[i][3],
                "pxls": pxls
            })
        return self.report_results
    
    def save_report_results(self, image_report_id:int, saving_path:str=None):
        """Guarda y exporta los datos del informe de análisis generado para la imagen hacia un archivo
        txt en la ruta dada.
        ---
        - saving_path: Es la ruta a la que se exportará el archivo con los datos del informe.
        """
        # registrando resultados del informe de la imagen
        image_id = self.model.create({
            "name": self.name,
            "extension": self.extension,
            "size": self.img.size,
            "histogram": self.generate_histogram(),
            "image_report_id": image_report_id,
            "image": self.img_to_b64(img=self.draws[0]),
            "last_edition": self.img_to_b64(img=self.img)
        })
        grain_model = SmTaggedGrainModel(
            user=self.model.db["user"],
            password=self.model.db["pw"]
        )
        if saving_path is None:
            for grain in self.report_results:
                grain_model.create({
                    "tag_name": grain['tag'],
                    "grain_size": grain['pxls'],
                    "mask_path": grain['path'],
                    "grain_image_id": image_id
                })
        else:
            # exportando resultados del informe de la imagen
            if not saving_path.endswith((".txt", ".TXT")):
                saving_path += ".txt"
            with open(saving_path, "a") as file:
                file.write(f"Imagen: {self.name}\n")
                for grain in self.report_results:
                    file.write(f"- {grain['tag']}: {grain['pxls']} píxeles\n")
                    grain_model.create({
                        "tag_name": grain['tag'],
                        "grain_size": grain['pxls'],
                        "mask_path": grain['path'],
                        "grain_image_id": image_id
                    })
                file.write("\n")

    def generate_histogram(self):
        """Genera y devuelve el histograma de la imagen original.\n
        """

        if self.histogram is None:
            self.histogram = self.draws[0].histogram()
        return self.histogram

    def save_img(self, saving_path:str=None):
        """Guarda la imagen con los cambios realizados en la dirección dada. Si es None
        se guarda en la dirección por defecto.
        """

        if saving_path is not None:
            self.img.save(
                fp=saving_path if saving_path.endswith((".png",".PNG")) else f"{saving_path}.png",
                format="PNG"
            )
        else:
            self.img.save(
                fp=f"{self.uploads_dir}/{self.name}",
                format="PNG"
            )
    
    def xcanvas_to_xreal(self, x_canvas:str):
        """Convierte la coordenada x de un píxel del canvas a la coordenada x del píxel equivalente
        en la imagen.
        ---
        - x_canvas: Es la coordenada x del punto en el canvas.
        """

        x_gui = x_canvas - self.gui_left_margin # Quitarle el espacio del canvas que sobra a la izquierda
        w_convertion = self.img.width / self.gui_width # Razon de conversion entre ancho en gui y ancho real
        return x_gui * w_convertion

    def ycanvas_to_yreal(self, y_canvas:str):
        """Convierte la coordenada y de un píxel del canvas a la coordenada y del píxel equivalente
        en la imagen.
        ---
        - y_canvas: Es la coordenada y del punto en el canvas.
        """

        y_gui = y_canvas - self.gui_top_margin # Quitar el espacio del canvas que sobra por arriba
        h_convertion = self.img.height / self.gui_height # Razon de conversion entre altura en gui y altura real
        return y_gui * h_convertion

    def img_to_b64(self, img:Image):
        """Convierte la imagen pasada por parametro de formato Image a formato string base 64
        """
        img_buffer = io.BytesIO()
        img.save(img_buffer, format="PNG")
        img_b64 = base64.b64encode(img_buffer.getvalue()).decode("utf-8")
        return img_b64

    def b64_to_img(self, img_b64:str):
        """Convierte la imagen pasada por parametro de formato string base 64 a formato Image
        """
        img_bytes = base64.b64decode(img_b64)
        return Image.open(io.BytesIO(img_bytes))

class SmImagesViewerController:

    def __init__(self, last_img):
        self.showed_img = 0
        self.last_img = last_img
    
    def has_previus(self):
        return True if self.showed_img > 0 else False

    def has_next(self):
        return True if self.showed_img < self.last_img else False
    
    def has_images(self):
        return self.has_next() or self.has_previus()

    def go_previus(self):
        self.showed_img = max(0, self.showed_img-1)
    
    def go_next(self):
        self.showed_img = min(self.showed_img+1, self.last_img)
    
    def go_new(self, new_last_img):
        self.showed_img += self.last_img + 1
        self.last_img = new_last_img
    
    def remove_showed(self):
        if self.showed_img == self.last_img:
            self.showed_img -= 1
        self.last_img -= 1
    
    def remove_all(self):
        self.last_img = -1
        self.showed_img = -1

class SmImagesEditorController:
    
    def __init__(self):

        self.pencil = {
            "x": 0, # x de la posicion inicial del pincel
            "y": 0, # y de la posicion inicial del pincel
            "last_x": 0, # x de la posicion final del pincel
            "last_y": 0, # y de la posicion final del pincel
            "left_limit": 0, # pixel limite del canvas hasta el que puede pintar el pincel hacia la izquierda
            "top_limit": 0, # pixel limite del canvas hasta el que puede pintar el pincel hacia arriba
            "right_limit": 0, # pixel limite del canvas hasta el que puede pintar el pincel hacia la derecha
            "bottom_limit": 0, # pixel limite del canvas hasta el que puede pintar el pincel hacia abajo
            "color": 'red', # color del pincel
            "thickness": 2
        }
        self.interval = 0 # contador de sincronización para el intervalo de dibujo
        self.drawable = False # bandera de sincronizacion para posibilidad de dibujo
        self.mode = "draw"  # bandera de modo de dibujo. Puede ser 'draw' para dibujo libre, 'crop' para recortar o 'mask' para dibujar mascara
        self.in_edition_image:SmImageController = None # referencia al controlador de la imagen en edicion

    def upd_pencil_coords(self, x:int=None, y:int=None, last_x:int=None, last_y:int=None):
        if x is not None:
            self.pencil["x"] = x
        if y is not None:
            self.pencil["y"] = y
        if last_x is not None:
            self.pencil["last_x"] = last_x
        if last_y is not None:
            self.pencil["last_y"] = last_y

    def upd_pencil_limits(self, canvas_w:int, canvas_h:int):
        img_size = self.in_edition_image.img.size
        prp = img_size[0]/img_size[1]               # razon de cambio entre altura/ancho de la foto original
        w_difference = canvas_w - img_size[0]       # diferencia entre ancho del canvas y ancho de la foto
        h_difference = canvas_h - img_size[1]       # diferencia entre altura del canvas y altura de la foto
        # si la diferencia de ancho < diferencia de altura, la img se topa antes con los bordes horizontales del canvas
        if w_difference < h_difference:             
            self.pencil["left_limit"] = 0
            self.pencil["right_limit"] = canvas_w
            self.pencil["top_limit"] = (canvas_h - (canvas_w/prp))/2
            self.pencil["bottom_limit"] = canvas_h - self.pencil["top_limit"]
        # si diferencia de ancho > diferencia de altura, la img se topa antes con los bordes verticales
        elif w_difference > h_difference: 
            self.pencil["left_limit"] = (canvas_w - (canvas_h*prp))/2
            self.pencil["right_limit"] = canvas_w - self.pencil["left_limit"]
            self.pencil["top_limit"] = 0
            self.pencil["bottom_limit"] = canvas_h
        # si la img es cuadrada, se topa antes con los bordes verticales, pero ambas dimensiones son iguales a la altura del canvas
        else: 
            self.pencil["left_limit"] = (canvas_w - canvas_h)/2
            self.pencil["right_limit"] = canvas_w - self.pencil["left_limit"]
            self.pencil["top_limit"] = 0
            self.pencil["bottom_limit"] = canvas_h
        self.in_edition_image.gui_width = self.pencil["right_limit"] - self.pencil["left_limit"]
        self.in_edition_image.gui_height = self.pencil["bottom_limit"] - self.pencil["top_limit"]
        self.in_edition_image.gui_left_margin = self.pencil["left_limit"]
        self.in_edition_image.gui_top_margin = self.pencil["top_limit"]

    def upd_pencil_stroke(self, color:str=None, thickness:int=None):
        if color is not None:
            self.pencil["color"] = color
        if thickness is not None:
            self.pencil["thickness"] = thickness

    def upd_edition_mode(self, mode:int=None, interval:int=None, drawable:bool=None):
        if mode is not None:
            self.mode = mode
        if interval is not None:
            self.interval = 0 if interval == 0 else self.interval+1
        if drawable is not None:
            self.drawable = drawable

    def can_start_draw(self, cursor_x:int, cursor_y:int):
        if self.mode != "draw":
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        return True

    def can_update_draw(self, cursor_x:int, cursor_y:int):
        if not self.mode == "draw":
            return False
        if not self.drawable:
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        self.interval += 1
        if not self.interval == 3:
            return False
        return True

    def can_end_draw(self):
        return self.mode == "draw"

    def can_start_crop(self, cursor_x:int, cursor_y:int):
        if self.mode != "crop":
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        return True
    
    def can_update_crop(self, cursor_x:int, cursor_y:int):
        if self.mode != "crop_started":
            return False
        if not self.drawable:
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        self.interval += 1
        if not self.interval == 3:
            return False
        return True

    def can_update_croprectangle(self, cursor_x:int, cursor_y:int):
        if self.mode != "on_crop":
            return False
        if not self.drawable:
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        self.interval += 1
        if not self.interval == 3:
            return False
        return True
 
    def can_end_crop(self):
        return self.mode == "on_crop"

    def can_start_mask(self):
        if not self.mode == "mask":
            return False
        if not self.pencil["left_limit"] <= self.pencil["last_x"] <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= self.pencil["last_y"] <= self.pencil["bottom_limit"]:
            return False
        return True
    
    def can_update_mask(self):
        if not self.mode == "mask_updating":
            return False
        if not self.pencil["left_limit"] <= self.pencil["last_x"] <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= self.pencil["last_y"] <= self.pencil["bottom_limit"]:
            return False
        return True

    def can_start_maskpath(self, cursor_x:int, cursor_y:int):
        if not self.mode == "mask_started":
            return False
        if not self.drawable:
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        self.interval += 1
        if not self.interval == 3:
            return False
        return True

    def can_update_maskpath(self, cursor_x:int, cursor_y:int):
        if not self.mode == "mask_updating":
            return False
        if not self.drawable:
            return False
        if not self.pencil["left_limit"] <= cursor_x <= self.pencil["right_limit"]:
            return False
        if not self.pencil["top_limit"] <= cursor_y <= self.pencil["bottom_limit"]:
            return False
        self.interval += 1
        if not self.interval == 3:
            return False
        return True

class SmReportsController:

    def __init__(self, user:SmUserController):
        self.user = user
        self.model = SmReportModel(
            user=self.user.username,
            password=self.user.password
        )
        self.listed_reports = None
        self.listed_images = None
        self.listed_grains = None
        
    def save_report(self):
        report_id = self.model.create()
        return report_id
    
    def load_reports(self):
        self.listed_reports = self.model.read()

    def load_report_details(self, report_index:int):
        report_id = self.listed_reports[report_index]["rep_id"]
        self.listed_images = SmImageModel(self.user.username, self.user.password).read_of(report_id)
        grain_model = SmTaggedGrainModel(self.user.username, self.user.password)
        self.listed_grains = []
        for image in self.listed_images:
            self.listed_grains.append(grain_model.read_of(image_id=image["img_id"]))
        self.detailed_report = report_index
    
    def detailed_report_name(self):
        return self.listed_reports[self.detailed_report]["rep_id"]

    def image_name(self, image_index:int):
        return self.listed_images[image_index]["img_name"]

    def image_b64src(self, image_index:int):
        return self.listed_images[image_index]["img_edition"]
    
    def image_size(self, image_index:int):
        return self.listed_images[image_index]["img_size"]

    def image_grains(self, image_index:int):
        image_grains = []
        for grain in self.listed_grains[image_index]:
            image_grains.append({
                "tag": grain["gr_tagname"],
                "pxls": grain["gr_size"]
            })
        return image_grains

    def delete_report(self, report_index) -> bool:
        report_id = self.listed_reports[report_index]["rep_id"]
        try:
            self.model.delete(report_id=report_id)
        except pg.Error as ex:
            return False
        return True

    def clean_listed_reports(self):
        self.listed_reports = None
        self.listed_images = None
        self.listed_grains = None

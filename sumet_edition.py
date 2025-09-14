import flet as ft
from calet.calet_button import *
from sumet_control import SmUserController, SmImageController, SmImagesViewerController, SmImagesEditorController
import matplotlib.pyplot as plt

class SmImage(ft.UserControl):
    
    def __init__(self, name:str, path:str, user:SmUserController):
        """Crea la presentación visual de una imagen en la app.\n
        ---
        - name: Es el nombre del archivo con la imagen.
        - path: Es la direccion del archivo original con la imagen.
        """

        super().__init__()
        # DATOS DE LA IMAGEN
        self.expand = True                                  # NO CAMBIAR (garantiza el correcto posicionamiento de la foto
                                                            # en el que sea su contenedor)
        self.editions = ft.Stack(controls=[])               # lista de canvas superpuestos sobre la imagen para ediciones en GUI
        self.tags = []                                      # Lista de etiquetas vinculadas a esta imagen
        self.controller = SmImageController(                # Objeto controlador de esta imagen
            name=name,
            path=path,
            user=user
        )

    def build(self):

        # IMAGEN
        self.image = ft.Container(
            image_src=self.controller.path,
            image_fit=ft.ImageFit.CONTAIN,
            content=self.editions
        )

        return self.image
    
    # METODOS DE ACCION
    def add_canvas(self, cv:ft.canvas.Canvas):
        """Agrega un nuevo canvas al stack editions\n
        ---
        - cv: Es el nuevo canvas para la siguiente edicion.
        """

        self.editions.controls.append(cv)
        self.update()
    
    def upd_canvas(self, mode:str):
        """Actualiza el modo de edicion que representa el ultimo canvas del stack de ediciones.\n
        ---
        - mode: Es el nuevo modo de edicion del ultimo canvas
        """

        if self.editions.controls[-1].data == "crop":
            self.editions.controls[-1].shapes.clear()
        if self.editions.controls[-1].data == "mask":
            if len(self.editions.controls[-1].shapes) > 0:
                if not isinstance(self.editions.controls[-1].shapes[-1], ft.canvas.Path):
                    self.editions.controls[-1].shapes.clear()
        self.editions.controls[-1].data = mode
        self.update()
    
    def edit(self, edition):
        """Agrega una nueva edicion al ultimo canvas del stack editions.\n
        ---
        - edition: Es la nueva edicion que se hara a la foto.
        """

        # editando la foto en frontend
        if self.editions.controls[-1].data == "draw":
            self.editions.controls[-1].shapes.append(edition)
        elif self.editions.controls[-1].data == "crop":
            self.editions.controls[-1].shapes.append(edition)
        elif self.editions.controls[-1].data == "mask":
            if isinstance(edition, ft.canvas.Path):
                self.editions.controls[-1].shapes.clear()
                self.tags.append(
                    SmImageTag(
                        tagged=self.editions.controls[-1],
                        tag_name=f"Grano {len(self.tags)+1}"
                    )
                )
            self.editions.controls[-1].shapes.append(edition)
        self.update()
        # procesando la edicion en backend
        if self.editions.controls[-1].data == "draw":
            if isinstance(edition, ft.canvas.Circle):
                self.controller.paint_circle(
                    x_canvas=edition.x,
                    y_canvas=edition.y,
                    radius=edition.radius,
                    color=edition.paint.color,
                    thickness=edition.paint.stroke_width
                )
            elif isinstance(edition, ft.canvas.Line):
                self.controller.paint_line(
                    x1_canvas=edition.x1,
                    y1_canvas=edition.y1,
                    x2_canvas=edition.x2,
                    y2_canvas=edition.y2,
                    color=edition.paint.color,
                    thickness=edition.paint.stroke_width
                )
        elif self.editions.controls[-1].data == "mask":
            if isinstance(edition, ft.canvas.Path):
                points_canvas = [(elem.x,elem.y) for elem in edition.elements]
                self.controller.paint_mask(
                    points_canvas=points_canvas,
                    color=edition.data,
                    tag=self.tags[-1].tag_name
                )

    def is_valid_mask(self):
        """Valida si el último canvas de la lista de ediciones posee el camino mínimo de 
        vértices necesario para que se pueda dibujar un polígono de máscara. Devuelve True
        si el canvas es de tipo 'mask', posee más de un objeto en su lista de shapes y tiene
        más de 2 objetos tipo Circle.
        """
        if self.editions.controls[-1].data != "mask":
            return False
        if len(self.editions.controls[-1].shapes) == 1:
            return False
        points = 0
        for shape in self.editions.controls[-1].shapes:
            if isinstance(shape, ft.canvas.Circle):
                points += 1
        return points > 2

    def upd_edition(self, crop_width:float=None, crop_height:float=None, x1:float=None, 
                    y1:float=None, color:str=None):
        """Actualiza los valores de todas las propiedades pasadas por parametro de la ultima edicion
        realizada sobre la imagen.
        ---
        - crop_width: Es el nuevo ancho del rectangulo de recorte.
        - crop_height: Es el nuevo alto del rectangulo de recorte.
        - x1: Es la nueva x del punto inicial de la ultima edicion (o final si es una linea de delimitacion de area). 
        - y1: Es la nueva y del punto inicial de la ultima edicion (o final si es una linea de delimitacion de area).
        - color: Es el nuevo color de la ultima edicion.
        """

        if self.editions.controls[-1].data == "crop":
            self.editions.controls[-1].shapes[-1].width = crop_width
            self.editions.controls[-1].shapes[-1].height = crop_height
            self.editions.controls[-1].shapes[-1].update()
        elif self.editions.controls[-1].data == "mask":
            if color is not None:
                self.editions.controls[-1].shapes[-1].paint.color = color
                self.editions.controls[-1].shapes[-1].update()
            elif x1 is not None and y1 is not None:
                self.editions.controls[-1].shapes[-1].x2 = x1
                self.editions.controls[-1].shapes[-1].y2 = y1
                self.editions.controls[-1].shapes[-1].update()

    def undo(self):
        """Deshace la ultima edicion hecha sobre los canvas de la imagen.\n
        """

        # caso 1: tiene mas de 1 canvas agregado
        if len(self.editions.controls) > 1:
            current_mode = self.editions.controls[-1].data
            # caso 1.1: el ultimo canvas esta vacio (canvas que nunca se uso => descartarlo)
            if len(self.editions.controls[-1].shapes) == 0:
                self.editions.controls.pop()
            # caso 1.2: el ultimo canvas no esta vacio (canvas que se uso => limpiarlo)
            if isinstance(self.editions.controls[-1].shapes[-1], ft.canvas.Path):
                self.tags.pop()
                self.controller.undo_edition(is_mask=True)
            elif self.editions.controls[-1].data != "crop":
                self.controller.undo_edition()
            self.editions.controls[-1].shapes.clear()
            self.editions.controls[-1].data = current_mode
        # caso 2: tiene un solo canvas agregado
        else:
            self.editions.controls[-1].shapes.clear()
            self.controller.undo_edition()
        self.update()

    def clean(self):
        """Borra todas las ediciones hechas a la imagen.\n
        """
        self.controller.clean_editions()
        self.editions.controls.clear()
        self.tags.clear()
        self.update()
    
    def done(self):
        """Elimina el ultimo canvas superpuesto en la imagen si no tiene ediciones.\n
        """
        if not self.editions.controls[-1].shapes:
            self.editions.controls.pop()
        elif self.editions.controls[-1].data == "mask":
            self.editions.controls.pop()
        self.update()

    def crop(self, start_x:float, start_y:float, end_x:float, end_y:float, saving_path:str):
        """Recorta y guarda un rectangulo de la imagen delimitado por dos puntos.\n
        ---
        - start_x: Es la x del canvas correspondiente al punto inicial del rectangulo a recortar.
        - start_y: Es la y del canvas correspondiente al punto inicial del rectangulo a recortar.
        - end_x: Es la x del canvas correspondiente al punto final del rectangulo a recortar.
        - end_y: Es la y del canvas correspondiente al punto final del rectangulo a recortar.
        - saving_path: Es la ruta donde se guardara el rectangulo a recortar.
        """
        self.controller.save_crop(
            saving_path=saving_path,
            x1_canvas = start_x,
            y1_canvas = start_y,
            x2_canvas = end_x,
            y2_canvas = end_y
        )

    def show_histogram(self):
        """Muestra el histograma de la imagen.\n
        """
        hg = self.controller.generate_histogram()
        red = hg[0:256]
        green = hg[256:512]
        blue = hg[512:768]

        plt.figure()
        plt.title(f"Histograma de la Imagen {self.controller.name}")
        plt.xlabel('Intensidad del color')
        plt.ylabel('Frecuencia')
        plt.plot(red, color='red', label='Rojo')
        plt.plot(green, color='green', label='Verde')
        plt.plot(blue, color='blue', label='Azul')

        plt.legend()
        plt.grid()
        plt.xlim([0, 255])  # Rango del eje x
        plt.ylim([0, max(max(red), max(green), max(blue))])  # Rango del eje y
        plt.show()
    
class SmImageTag:

    def __init__(self, tagged:ft.canvas.Canvas, tag_name:str):
        """Crea una instancia de etiqueta para una imagen.\n
        ---
        - tagged: Es el control canvas que será etiquetado.
        - tag_name: Es el nombre con el que se etiquetará el canvas.
        """
        self.tagged = tagged
        self.tag_name = tag_name
        self.remove_btag = None

    def focus(self):
        """Enfoca el grano delimitado en el canvas etiquetado.\n
        """
        elems = self.tagged.shapes[-1].elements
        for i in range(1, len(elems)+1):
            if i < len(elems):
                self.tagged.shapes.insert(
                    0, ft.canvas.Line(
                        x1=elems[i-1].x,
                        y1=elems[i-1].y,
                        x2=elems[i].x,
                        y2=elems[i].y,
                        paint=ft.Paint(
                            color=self.tagged.shapes[-1].paint.color.split(",")[0],
                            stroke_width=3,
                            stroke_cap=ft.StrokeCap.ROUND,
                            stroke_join=ft.StrokeJoin.ROUND
                        )
                    )
                )
            else:
                self.tagged.shapes.insert(
                    0, ft.canvas.Line(
                        x1=elems[i-1].x,
                        y1=elems[i-1].y,
                        x2=elems[0].x,
                        y2=elems[0].y,
                        paint=ft.Paint(
                            color=self.tagged.shapes[-1].paint.color.split(",")[0],
                            stroke_width=3,
                            stroke_cap=ft.StrokeCap.ROUND,
                            stroke_join=ft.StrokeJoin.ROUND
                        )
                    )
                )
        self.tagged.update()
    
    def blur(self):
        """Desenfoca el grano delimitado en el canvas etiquetado.\n
        """

        del self.tagged.shapes[:-1]
        self.tagged.update()

class SmImagesViewer(ft.UserControl):

    def __init__(self, theme:ClTheme, images:list[SmImage], upd_app):
        super().__init__()
        self.theme = theme
        self.images = images
        self.upd_app = upd_app
        self.controller = SmImagesViewerController(last_img=len(images)-1)

    def build(self):

        # VISOR DE FOTOS
        # - foto actual
        self.actual_image = ft.Container(
            expand=True,
            alignment=ft.alignment.center,
            content=self.images[self.controller.showed_img]
        )
        # - boton 'ir a la foto anterior'
        self.b_previus_image = ClTextButton(
            theme=self.theme,
            icon=ft.icons.NAVIGATE_BEFORE,
            content_size=20,
            rounded=False,
            action=self.b_previus_image_clicked
        )
        self.b_previus_image.visible = self.controller.has_previus()
        # - boton 'ir a la foto siguiente'
        self.b_next_image = ClTextButton(
            theme=self.theme,
            icon=ft.icons.NAVIGATE_NEXT,
            content_size=20,
            rounded=False,
            action=self.b_next_image_clicked
        )
        self.b_next_image.visible = self.controller.has_next()
        # - visor
        self.viewer = ft.Container(
            expand=True,
            alignment=ft.alignment.center,
            content=ft.Row(
                spacing=0,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        expand=1,
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[self.b_previus_image]
                            )
                        ]
                    ),
                    ft.Column(
                        expand=6,
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[self.actual_image]
                    ),
                    ft.Column(
                        expand=1,
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[self.b_next_image]
                            )
                        ]
                    )
                ]
            )
        )

        return self.viewer
    
    # METODOS MANEJADORES DE EVENTOS
    def b_previus_image_clicked(self, e:ft.TapEvent):
        self.controller.go_previus()
        self.actual_image.content = self.images[self.controller.showed_img]
        self.upd_app(title=f"SuMetApp - {self.images[self.controller.showed_img].controller.name}")
        self.b_previus_image.visible = self.controller.has_previus()
        self.b_next_image.visible = True
        self.update()
    
    def b_next_image_clicked(self, e:ft.TapEvent):
        self.controller.go_next()
        self.actual_image.content = self.images[self.controller.showed_img]
        self.upd_app(title=f"SuMetApp - {self.images[self.controller.showed_img].controller.name}")
        self.b_previus_image.visible = True
        self.b_next_image.visible = self.controller.has_next()
        self.update()

    # METODOS DE ACCION
    def showed_image(self):
        return self.images[self.controller.showed_img]

    def add_images(self, images:list[SmImage]):

        self.images = self.images + images
        self.actual_image.content = images[0]
        self.upd_app(title=f"SuMetApp - {images[0].controller.name}")
        self.controller.go_new(new_last_img=len(self.images)-1)
        self.b_previus_image.visible = self.controller.has_previus()
        self.b_next_image.visible = self.controller.has_next()
        self.update()
    
    def discard_images(self, all:bool=False):
        """Descarta determinadas imagenes cargadas.\n
        ---
        - all: Es una bandera indicando si deben ser descartadas todas las imagenes o solo
                la que se esta visualizando.
        """
        if all:
            self.images.clear()
            self.controller.remove_all()
        else:
            self.images.pop(self.controller.showed_img)
            self.controller.remove_showed()
            if self.controller.has_images():
                self.actual_image.content = self.images[self.controller.showed_img]
                self.b_previus_image.visible = self.controller.has_previus()
                self.b_next_image.visible = self.controller.has_next()
        self.update()

    def lock_carrousel(self):
        self.b_previus_image.visible = False
        self.b_next_image.visible = False
        self.update()
    
    def unlock_carrousel(self):
        self.b_previus_image.visible = self.controller.has_previus()
        self.b_next_image.visible = self.controller.has_next()
        self.update()

class SmEditorToolsBar(ft.UserControl):
    
    def __init__(self, theme:ClTheme, items:list=[], hidden_x=-1.1, showed_x=0, title:str=None, expand=False):
        """Crea una barra de acciones lateral. Las barras de acciones laterales se usan para
        mostrar acciones especificas de cada estado de la app, como por ejemplo las de 
        edicion.
        ---
        - theme: Es el tema actual de la app.
        - items: Es la lista de elementos que se mostraran en la barra de acciones.
        - expand: Es una bandera indicando cuando la barra lateral debe expandirse o no.
        """

        super().__init__()
        self.theme = theme
        self.items = items
        self.hidden_x = hidden_x
        self.showed_x = showed_x
        self.title = title
        self.offset = ft.Offset(hidden_x,0)
        self.animate_offset = 100
        self.expand = expand
    
    def build(self):

        # BARRA DE ACCIONES
        # - titulo de la barra
        if self.title is not None:
            self.bar_title = ft.Row(
                alignment=ft.MainAxisAlignment.START,
                controls=[
                    ft.Container(
                        alignment=ft.alignment.center,
                        margin=ft.margin.only(left=10),
                        content=ft.Text(
                            value=self.title,
                            color=self.theme.font_one,
                            size=11,
                            text_align=ft.TextAlign.CENTER
                        )
                    )
                ]
            )
        # - barra
        self.bar = ft.Container(
            padding=5,
            border_radius=10,
            bgcolor=self.theme.background_two,
            alignment=ft.alignment.center,
            margin=ft.margin.only(left=10),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=2,
                color="black",
                blur_style=ft.ShadowBlurStyle.OUTER
            ),
            content=ft.Column(
                spacing=5,
                controls=self.items
            )
        )

        return ft.Column(
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Row(controls=[self.bar_title]),
                ft.Row(controls=[self.bar])
            ] if self.title is not None else [
                ft.Row(controls=[self.bar])
            ]
        )
    
    # METODOS DE ACCION
    def show_bar(self):
        self.offset.x = self.showed_x
        self.update()

    def hide_bar(self):
        self.offset.x = self.hidden_x
        self.update()

    def showed(self):
        return self.offset.x == self.showed_x

class SmEditorTagsBar(ft.UserControl):
    
    def __init__(self, theme:ClTheme, header:str, items:list=[], showed_x:int=0, hidden_x:int=1.1):
        """Crea una barra de acciones lateral. Las barras de acciones laterales se usan para
        mostrar acciones especificas de cada estado de la app, como por ejemplo las de 
        edicion.
        ---
        - theme: Es el tema actual de la app.
        - header: Es el texto a mostrar en el encabezado de la barra de menú lateral.
        - items: Es la lista de elementos que se mostraran en la barra de acciones.
        - expand: Es una bandera indicando cuando la barra de menú lateral debe expandirse o no.
        """

        super().__init__()
        self.theme = theme
        self.header = header
        self.items = items
        self.showed_x = showed_x
        self.hidden_x = hidden_x
        self.offset = ft.Offset(hidden_x, 0)
        self.animate_offset = 100
        self.width = 200
    
    def build(self):

        # CONTENIDO DE LA BARRA DE ETIQUETAS
        # - encabezado
        self.bar_header = ft.Container(
            padding=5,
            alignment=ft.alignment.center_left,
            content=ft.Text(
                value=self.header,
                color=self.theme.font_one
            )
        )
        # - lista de etiquetas
        self.tags_list = ft.Container(
            expand=True,
            padding=5,
            border_radius=10,
            bgcolor=self.theme.secondary_block,
            alignment=ft.alignment.center,
            content=ft.Column(
                spacing=5,
                controls=self.items
            )
        )
        # - barra
        self.bar = ft.Container(
            width=self.width,
            padding=5,
            margin = ft.margin.only(right=10),
            border_radius=10,
            bgcolor=self.theme.background_two,
            alignment=ft.alignment.center,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=2,
                color="black",
                blur_style=ft.ShadowBlurStyle.OUTER
            ),
            content=ft.Column(
                spacing=5,
                controls=[
                    ft.Row(controls=[self.bar_header]),
                    ft.Row(expand=True, controls=[self.tags_list])
                ]
            )
        )

        return self.bar

    # METODOS DE ACCION
    def show_bar(self):
        self.offset.x = self.showed_x
        self.update()

    def hide_bar(self):
        self.offset.x = self.hidden_x
        self.update()

    def showed(self):
        return self.offset.x == self.showed_x

    def fill(self, items:list[ClSelectButton]):
        """Rellena la lista de etiquetas con una lista de botones asociados a etiquetas pasados por parámetro.\n
        ---
        - items: Es la lista con los botones de etiqueta que se mostrarán en la lista.
        """

        self.items = items
        self.tags_list.content.controls = items
        self.update()
    
    def add(self, item:ClSelectButton):
        """Agrega un nuevo botón de etiqueta a la lista de etiquetas.\n
        ---
        - item: Es botón de etiqueta que se agregará a la lista.
        """

        self.items.append(item)
        self.tags_list.content.controls.append(item)
        self.update()
    
    def remove(self, item:SmImageTag):
        """Elimina el botón de etiqueta del menú lateral vinculado a la etiqueta pasada
        por parámetro.
        ---
        - item: Es la etiqueta a la que está vinculada el botón a eliminar.
        """

        self.items.remove(item)
        self.tags_list.content.controls.remove(item)
        self.update()

    def clean(self):
        """Elimina todos los botones de etiqueta de la lista.\n
        """
        
        self.items.clear()
        self.tags_list.content.controls.clear()
        self.update()

class SmTagButton(ClTextButton):

    def __init__(self, theme:ClTheme, tag:SmImageTag, 
                 content_size:int=16, width:int=None, height:int=None,
                 rounded:bool=True, expand:bool|int=False, enabled:bool=True,
                 data=None, action=None, hover_action=None):

        super().__init__(
            theme=theme,
            text=tag.tag_name,
            icon=ft.icons.SELL,
            hover_icon=ft.icons.SELL,
            content_size=content_size,
            width=width,
            height=height,
            expand=expand,
            rounded=rounded,
            enabled=enabled,
            data=data,
            action=action,
            hover_action=hover_action
        )
        self.tag = tag

    def build(self):
        super().build()
        self.button_text.text_align = ft.TextAlign.LEFT
        self.button.content.alignment = ft.MainAxisAlignment.START
        return self.button
    
    def b_hovered(self, e: ft.HoverEvent):
        super().b_hovered(e)
        if e.data == "true":
            self.tag.focus()
        else:
            self.tag.blur()
        self.update()

class SmImagesEditor(ft.UserControl):
    
    def __init__(self, theme:ClTheme, notify=None, fn_set_can_undo=None):
        """Crea un editor de imagenes para la app. Este se encargara de gestionar todas
        las acciones y eventos relacionados con la edicion y visualizacion de imagenes
        cargadas en la app.
        ---
        - theme: Es el tema actual de la app.
        - notify: Es una referencia al metodo de notificar definido en la clase
                    SmContentBody.
        """

        super().__init__()
        self.theme = theme
        self.notify = notify
        self.fn_set_can_undo = fn_set_can_undo
        self.in_edition_image = None
        self.controller = SmImagesEditorController()

    def build(self):

        # BARRA FLOTANTE DE CONFIGURACIÓN DEL PINCEL
        # - boton 'paleta de colores del pincel'
        self.b_palette = ClNavButton(
            theme=self.theme,
            label="Colores",
            icon=ft.icons.COLOR_LENS_OUTLINED,
            selected_icon=ft.icons.COLOR_LENS,
            content_size=16,
            width=60,
            rounded=False,
            action=self.b_palette_clicked
        )
        # - boton 'grosor del trazo del pincel'
        self.b_thickness = ClNavButton(
            theme=self.theme,
            label="Grosor del trazo",
            icon=ft.icons.LINE_WEIGHT_OUTLINED,
            selected_icon=ft.icons.LINE_WEIGHT,
            content_size=16,
            width=60,
            rounded=False,
            action=self.b_thickness_clicked
        )
        # - barra de configuracion
        self.config_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            title="Configuración",
            items=[
                self.b_palette,
                self.b_thickness,
            ]
        )

        # BARRA FLOTANTE DE MODOS DE PINCEL
        # - boton 'modo dibujo libre'
        self.b_draw = ClNavButton(
            theme=self.theme,
            label="Dibujar",
            icon=ft.icons.DRAW_OUTLINED,
            selected_icon=ft.icons.DRAW,
            content_size=16,
            width=60,
            rounded=False,
            action=self.b_draw_clicked
        )
        # - boton 'modo recortar'
        self.b_crop = ClNavButton(
            theme=self.theme,
            label="Recortar",
            icon=ft.icons.CROP_OUTLINED,
            selected_icon=ft.icons.CROP,
            content_size=16,
            width=60,
            rounded=False,
            action=self.b_crop_clicked
        )
        # - boton 'modo máscara de área'
        self.b_mask = ClNavButton(
            theme=self.theme,
            label="Máscara de área",
            icon=ft.icons.SQUARE_OUTLINED,
            selected_icon=ft.icons.SQUARE,
            content_size=16,
            width=60,
            rounded=False,
            action=self.b_mask_clicked
        )
        # - barra de modos
        self.modes_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            title="Herramientas",
            items=[
                self.b_draw,
                self.b_crop,
                self.b_mask,
            ],
        )

        # BARRA FLOTANTE CON LA PALETA DE COLORES
        # - blanco
        self.b_white = ClColorButton(
            theme=self.theme,
            color=ft.colors.WHITE,
            width=40,
            action=self.b_color_clicked
        )
        # - negro
        self.b_black = ClColorButton(
            theme=self.theme,
            color=ft.colors.BLACK,
            width=40,
            action=self.b_color_clicked
        )
        # - marron
        self.b_brown = ClColorButton(
            theme=self.theme,
            color=ft.colors.BROWN,
            width=40,
            action=self.b_color_clicked
        )
        # - rojo
        self.b_red = ClColorButton(
            theme=self.theme,
            color=ft.colors.RED,
            width=40,
            selected=True,
            action=self.b_color_clicked
        )
        # - naranja
        self.b_orange = ClColorButton(
            theme=self.theme,
            color=ft.colors.ORANGE,
            width=40,
            action=self.b_color_clicked
        )
        # - amarillo
        self.b_yellow = ClColorButton(
            theme=self.theme,
            color=ft.colors.YELLOW,
            width=40,
            action=self.b_color_clicked
        )
        # - verde
        self.b_green = ClColorButton(
            theme=self.theme,
            color=ft.colors.GREEN,
            width=40,
            action=self.b_color_clicked
        )
        # - cian
        self.b_cyan = ClColorButton(
            theme=self.theme,
            color=ft.colors.CYAN,
            width=40,
            action=self.b_color_clicked
        )
        # - azul
        self.b_blue = ClColorButton(
            theme=self.theme,
            color=ft.colors.BLUE,
            width=40,
            action=self.b_color_clicked
        )
        # - indigo
        self.b_indigo = ClColorButton(
            theme=self.theme,
            color=ft.colors.INDIGO,
            width=40,
            action=self.b_color_clicked
        )
        # - violeta
        self.b_purple = ClColorButton(
            theme=self.theme,
            color=ft.colors.PURPLE,
            width=40,
            action=self.b_color_clicked
        )
        # - paleta de colores
        self.palette_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            showed_x=1.4,
            items=[
                self.b_white,
                self.b_black,
                self.b_brown,
                self.b_red,
                self.b_orange,
                self.b_yellow,
                self.b_green,
                self.b_cyan,
                self.b_blue,
                self.b_indigo,
                self.b_purple,
            ]
        )

        # BARRA FLOTANTE CON OPCIONES DE GROSOR DEL PINCEL
        # - boton 'aumentar grosor'
        self.b_add_thickness = ClTextButton(
            theme=self.theme,
            icon=ft.icons.ADD,
            width=40,
            height=40,
            action=self.b_add_thickness_clicked
        )
        # - boton 'disminuir grosor'
        self.b_remove_thickness = ClTextButton(
            theme=self.theme,
            icon=ft.icons.REMOVE,
            width=40,
            height=40,
            action=self.b_remove_thickness_clicked
        )
        # - contador de grosor
        self.thickness_counter = ft.Container(
            alignment=ft.alignment.center,
            bgcolor=self.theme.secondary_block,
            padding=10,
            width=40,
            height=40,
            border_radius=5,
            content=ft.Text(
                value=self.controller.pencil["thickness"],
                color=self.theme.primary,
                text_align=ft.TextAlign.CENTER,
                weight=ft.FontWeight.BOLD
            )
        )
        # - barra de botones
        self.thickness_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            showed_x=1.4,
            items=[
                self.b_add_thickness,
                self.thickness_counter,
                self.b_remove_thickness
            ]
        )

        # BARRA FLOTANTE CON ACCIONES DE RECORTE
        # - boton 'confirmar recorte'
        self.b_do_crop = ClAcceptButton(
            theme=self.theme,
            icon=ft.icons.DONE,
            width=40,
            height=40,
            action=self.b_do_crop_clicked
        )
        # - boton 'cancelar recorte'
        self.b_cancel_crop = ClCancelButton(
            theme=self.theme,
            icon=ft.icons.CANCEL,
            width=40,
            height=40,
            action=self.b_cancel_crop_clicked
        )
        # - barra de botones
        self.crop_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            showed_x=1.4,
            items=[
                self.b_do_crop,
                self.b_cancel_crop
            ]
        )

        # BARRA FLOTANTE CON ACCIONES DE MASCARA
        # - boton "cerrar contorno"
        self.b_done_mask = ClAcceptButton(
            theme=self.theme,
            icon=ft.icons.DONE,
            width=40,
            height=40,
            action=self.b_done_mask_clicked
        )
        # - boton "cancelar contorno"
        self.b_cancel_mask = ClCancelButton(
            theme=self.theme,
            icon=ft.icons.CANCEL,
            width=40,
            height=40,
            action=self.b_cancel_mask_clicked
        )
        # - barra
        self.mask_toolsbar = SmEditorToolsBar(
            theme=self.theme,
            showed_x=1.4,
            items=[
                self.b_done_mask,
                self.b_cancel_mask
            ]
        )

        # BARRA FLOTANTE CON LISTA DE ETIQUETAS
        # - barra de etiquetas
        self.tagsbar = SmEditorTagsBar(
            theme=self.theme,
            header="Etiquetas",
        )

        # EDITOR
        self.editor = ft.Stack(
            controls=[
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(expand=True),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.palette_toolsbar]
                        ),
                        ft.Row(expand=True)
                    ]
                ),
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(expand=True),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.thickness_toolsbar]
                        ),
                        ft.Row(expand=True)
                    ]
                ),
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(expand=True),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.crop_toolsbar]
                        ),
                        ft.Row(expand=True)
                    ]
                ),
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(expand=True),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.mask_toolsbar]
                        ),
                        ft.Row(expand=True)
                    ]
                ),
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(expand=True),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.config_toolsbar]
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.START,
                            controls=[self.modes_toolsbar]
                        ),
                        ft.Row(expand=True)
                    ]
                ),
                ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            expand=True,
                            alignment=ft.MainAxisAlignment.END,
                            controls=[self.tagsbar]
                        ),
                    ]
                ),
            ]
        )

        return self.editor
    
    # METODOS MANEJADORES DE EVENTOS
    def b_palette_clicked(self, e:ft.TapEvent):
        if self.b_palette.selected:
            self.palette_toolsbar.show_bar()
            if self.b_thickness.selected:
                self.b_thickness.upd(selected=False)
                self.thickness_toolsbar.hide_bar()
        else:
            self.palette_toolsbar.hide_bar()
        self.update()

    def b_color_clicked(self, e:ft.TapEvent):
        {
            ft.colors.WHITE: self.b_white,
            ft.colors.BLACK: self.b_black,
            ft.colors.BROWN: self.b_brown,
            ft.colors.RED: self.b_red,
            ft.colors.ORANGE: self.b_orange,
            ft.colors.YELLOW: self.b_yellow,
            ft.colors.GREEN: self.b_green,
            ft.colors.CYAN: self.b_cyan,
            ft.colors.BLUE: self.b_blue,
            ft.colors.INDIGO: self.b_indigo,
            ft.colors.PURPLE: self.b_purple,
        }[self.controller.pencil["color"]].upd(selected=False)
        self.controller.upd_pencil_stroke(color=e.control.data.color)
        self.update()

    def b_thickness_clicked(self, e:ft.TapEvent):
        if self.b_thickness.selected:
            self.thickness_toolsbar.show_bar()
            if self.b_palette.selected:
                self.b_palette.upd(selected=False)
                self.palette_toolsbar.hide_bar()
        else:
            self.thickness_toolsbar.hide_bar()
        self.update()

    def b_add_thickness_clicked(self, e:ft.TapEvent):
        thickness = min(int(self.thickness_counter.content.value)+1, 9)
        self.controller.upd_pencil_stroke(thickness=thickness)
        self.thickness_counter.content.value = thickness
        self.thickness_counter.content.update()
        self.update()

    def b_remove_thickness_clicked(self, e:ft.TapEvent):
        thickness = max(1, int(self.thickness_counter.content.value)-1)
        self.controller.upd_pencil_stroke(thickness=thickness)
        self.thickness_counter.content.value = thickness
        self.thickness_counter.content.update()
        self.update()

    def b_draw_clicked(self, e:ft.TapEvent):
        self.controller.upd_edition_mode(mode="draw", interval=0, drawable=False)
        self.in_edition_image.upd_canvas(mode="draw")
        self.b_draw.upd(selected=True)
        if self.b_crop.selected:
            self.b_crop.upd(selected=False)
            if self.crop_toolsbar.showed():
                self.crop_toolsbar.hide_bar()
        if self.b_mask.selected:
            self.b_mask.upd(selected=False)
            if self.mask_toolsbar.showed():
                self.crop_toolsbar.hide_bar()
        if self.b_palette.selected:
            self.b_palette.upd(selected=False)
            self.palette_toolsbar.hide_bar()
        if self.b_thickness.selected:
            self.b_thickness.upd(selected=False)
            self.thickness_toolsbar.hide_bar()
        self.update()
    
    def b_crop_clicked(self, e:ft.TapEvent):
        self.controller.upd_edition_mode(mode="crop", interval=0, drawable=False)
        self.in_edition_image.upd_canvas(mode="crop")
        self.b_crop.upd(selected=True)
        if self.b_draw.selected:
            self.b_draw.upd(selected=False)
        if self.b_mask.selected:
            self.b_mask.upd(selected=False)
            if self.mask_toolsbar.showed():
                self.mask_toolsbar.hide_bar()
        if self.b_palette.selected:
            self.b_palette.upd(selected=False)
            self.palette_toolsbar.hide_bar()
        if self.b_thickness.selected:
            self.b_thickness.upd(selected=False)
            self.thickness_toolsbar.hide_bar()
        self.update()

    def b_do_crop_clicked(self, e:ft.TapEvent):
        self.fpk_save_crop = ft.FilePicker(on_result=self.fpk_save_crop_resolved)
        self.page.overlay.append(self.fpk_save_crop)
        self.page.update()
        self.fpk_save_crop.save_file(
            dialog_title="Seleccione dónde guardar el área recortada...",
            file_name=f"crop_of_{self.in_edition_image.controller.name}",
            file_type=ft.FilePickerFileType.IMAGE,
            allowed_extensions=['png']
        )
    
    def fpk_save_crop_resolved(self, e:ft.FilePickerResultEvent):
        self.page.overlay.remove(self.fpk_save_crop)
        self.page.update()
        if e.path is not None:
            self.in_edition_image.crop(
                start_x=self.controller.pencil["x"],
                start_y=self.controller.pencil["y"],
                end_x=self.controller.pencil["last_x"],
                end_y=self.controller.pencil["last_y"],
                saving_path=e.path
            )
            self.in_edition_image.undo()
            self.crop_toolsbar.hide_bar()
            self.notify(
                title="Guardado Exitoso",
                text="El área seleccionada se recortó y guardó satisfactoriamente.",
                notification="success"
            )
            self.update()

    def b_cancel_crop_clicked(self, e:ft.TapEvent):
        self.controller.upd_edition_mode(mode="crop", interval=0, drawable=False)
        self.in_edition_image.undo()
        self.crop_toolsbar.hide_bar()
        self.update()

    def b_mask_clicked(self, e:ft.TapEvent):
        self.controller.upd_edition_mode(mode="mask", interval=0, drawable=False)
        self.in_edition_image.upd_canvas(mode="mask")
        self.b_mask.upd(selected=True)
        if self.b_draw.selected:
            self.b_draw.upd(selected=False)
        if self.b_crop.selected:
            self.b_crop.upd(selected=False)
            if self.crop_toolsbar.showed():
                self.crop_toolsbar.hide_bar()
        if self.b_palette.selected:
            self.b_palette.upd(selected=False)
            self.palette_toolsbar.hide_bar()
        if self.b_thickness.selected:
            self.b_thickness.upd(selected=False)
            self.thickness_toolsbar.hide_bar()
        self.update()

    def b_done_mask_clicked(self, e:ft.TapEvent):
        path = ft.canvas.Path(
            data=self.controller.pencil["color"],
            elements=[],
            paint=ft.Paint(
                color=ft.colors.with_opacity(0.5, self.controller.pencil["color"]),
                stroke_width=self.controller.pencil["thickness"],
                stroke_cap=ft.StrokeCap.ROUND,
                stroke_join=ft.StrokeJoin.ROUND,
                style=ft.PaintingStyle.FILL
            )
        )
        shapes = self.in_edition_image.editions.controls[-1].shapes
        for shape in shapes:
            if isinstance(shape, ft.canvas.Circle):
                if shape is shapes[0]:
                    path.elements.append(ft.canvas.Path.MoveTo(x=shape.x,y=shape.y))
                else:
                    path.elements.append(ft.canvas.Path.LineTo(x=shape.x,y=shape.y))
        self.in_edition_image.edit(path)
        self.in_edition_image.add_canvas(
            ft.canvas.Canvas(
                data="mask",
                expand=True,
                shapes=[],
                content=ft.GestureDetector(
                    on_pan_start=self.gd_pan_started,
                    on_pan_update=self.gd_pan_updated,
                    on_pan_end=self.gd_pan_ended,
                    on_hover=self.gd_hovered,
                    on_tap=self.gd_tapped
                )
            )
        )
        if self.tagsbar.showed():
            self.tagsbar.clean()
            self.tagsbar.fill([
                SmTagButton(
                    theme=self.theme,
                    tag=tag,
                    content_size=12,
                ) for tag in self.in_edition_image.tags
            ])
        self.controller.upd_edition_mode(mode="mask", interval=0, drawable=False)
        self.mask_toolsbar.hide_bar()
        self.update()
                
    def b_cancel_mask_clicked(self, e:ft.TapEvent):
        self.controller.upd_edition_mode(mode="mask", interval=0, drawable=False)
        self.in_edition_image.undo()
        self.mask_toolsbar.hide_bar()
        self.update()

    def cv_resized(self, e:ft.canvas.CanvasResizeEvent):
        if self.in_edition_image is not None:
            self.controller.upd_pencil_limits(
                canvas_w=e.width,
                canvas_h=e.height
            )

    def gd_pan_started(self, e:ft.DragStartEvent):
        if self.controller.can_start_draw(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.edit(
                ft.canvas.Circle(
                    x=e.local_x,
                    y=e.local_y,
                    radius=self.controller.pencil["thickness"]/2,
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=self.controller.pencil["thickness"],
                        stroke_join=ft.StrokeJoin.ROUND,
                        stroke_cap=ft.StrokeCap.ROUND
                    )
                )
            )
            self.controller.upd_pencil_coords(x=e.local_x, y=e.local_y)
            self.controller.upd_edition_mode(interval=1, drawable=True)
            self.update()
        elif self.controller.can_start_crop(cursor_x=e.local_x, cursor_y=e.local_y):
            if self.crop_toolsbar.showed():
                self.crop_toolsbar.hide_bar()
                self.in_edition_image.undo()
            self.in_edition_image.edit(
                ft.canvas.Circle(
                    x=e.local_x,
                    y=e.local_y,
                    radius=5,
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=self.controller.pencil["thickness"],
                        stroke_join=ft.StrokeJoin.ROUND,
                        stroke_cap=ft.StrokeCap.ROUND
                    )
                )
            )
            self.controller.upd_pencil_coords(x=e.local_x, y=e.local_y)
            self.controller.upd_edition_mode(mode="crop_started", drawable=True)
            self.update()

    def gd_pan_updated(self, e:ft.DragUpdateEvent):
        if self.controller.can_update_draw(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.edit(
                ft.canvas.Line(
                    x1=self.controller.pencil["x"],
                    y1=self.controller.pencil["y"],
                    x2=e.local_x,
                    y2=e.local_y,
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=self.controller.pencil["thickness"],
                        stroke_join=ft.StrokeJoin.ROUND,
                        stroke_cap=ft.StrokeCap.ROUND
                    )
                )
            )
            self.controller.upd_pencil_coords(x=e.local_x, y=e.local_y)
            self.controller.upd_edition_mode(interval=0)
            self.update()
        elif self.controller.can_update_crop(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.edit(
                ft.canvas.Rect(
                    x=self.controller.pencil["x"],
                    y=self.controller.pencil["y"],
                    width=e.local_x-self.controller.pencil["x"],
                    height=e.local_y-self.controller.pencil["y"],
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=2,
                        stroke_cap=ft.StrokeCap.ROUND,
                        stroke_join=ft.StrokeJoin.ROUND,
                        style=ft.PaintingStyle.STROKE
                    )
                )
            )
            self.controller.upd_pencil_coords(last_x=e.local_x, last_y=e.local_y)
            self.controller.upd_edition_mode(mode="on_crop", interval=0)
            self.update()
        elif self.controller.can_update_croprectangle(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.upd_edition(
                crop_width=e.local_x-self.controller.pencil["x"],
                crop_height=e.local_y-self.controller.pencil["y"],
            )
            self.controller.upd_pencil_coords(last_x=e.local_x, last_y=e.local_y)
            self.controller.upd_edition_mode(interval=0)
            self.update()

    def gd_pan_ended(self, e:ft.DragEndEvent):
        if self.controller.can_end_draw():
            self.in_edition_image.add_canvas(
                ft.canvas.Canvas(
                    data="draw",
                    expand=True,
                    shapes=[],
                    content=ft.GestureDetector(
                        on_pan_start=self.gd_pan_started,
                        on_pan_update=self.gd_pan_updated,
                        on_pan_end=self.gd_pan_ended,
                        on_hover=self.gd_hovered,
                        on_tap=self.gd_tapped
                    )
                )
            )
            self.controller.upd_edition_mode(interval=0, drawable=False)
            self.update()
        elif self.controller.can_end_crop():
            self.in_edition_image.edit(
                ft.canvas.Circle(
                    x=self.controller.pencil["last_x"],
                    y=self.controller.pencil["last_y"],
                    radius=5,
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=self.controller.pencil["thickness"],
                        stroke_join=ft.StrokeJoin.ROUND,
                        stroke_cap=ft.StrokeCap.ROUND
                    )
                )
            )
            self.crop_toolsbar.show_bar()
            self.controller.upd_edition_mode(mode="crop", interval=0, drawable=False)
            self.update()

    def gd_hovered(self, e:ft.HoverEvent):
        if self.controller.mode in ("mask", "mask_started", "mask_updating"):
            self.controller.upd_pencil_coords(last_x=e.local_x, last_y=e.local_y)
        if self.controller.can_start_maskpath(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.edit(
                ft.canvas.Line(
                    x1=self.controller.pencil["x"],
                    y1=self.controller.pencil["y"],
                    x2=e.local_x,
                    y2=e.local_y,
                    paint=ft.Paint(
                        color=ft.colors.with_opacity(0.5, self.controller.pencil["color"]),
                        stroke_width=2,
                        stroke_cap=ft.StrokeCap.ROUND,
                        stroke_join=ft.StrokeJoin.ROUND
                    )
                )
            )
            self.controller.upd_edition_mode(mode="mask_updating", interval=0)
            self.update()
        elif self.controller.can_update_maskpath(cursor_x=e.local_x, cursor_y=e.local_y):
            self.in_edition_image.upd_edition(
                x1=e.local_x, 
                y1=e.local_y
            )
            self.controller.upd_edition_mode(interval=0)
            self.update()
    
    def gd_tapped(self, e:ft.ControlEvent):
        if self.controller.can_start_mask() or self.controller.can_update_mask():
            self.in_edition_image.edit(
                ft.canvas.Circle(
                    x=self.controller.pencil["last_x"],
                    y=self.controller.pencil["last_y"],
                    radius=5,
                    paint=ft.Paint(
                        color=self.controller.pencil["color"],
                        stroke_width=self.controller.pencil["thickness"],
                        stroke_cap=ft.StrokeCap.ROUND,
                        stroke_join=ft.StrokeJoin.ROUND
                    )
                )
            )
            self.controller.upd_edition_mode(mode="mask_started", interval=0, drawable=True)
            self.controller.upd_pencil_coords(x=self.controller.pencil["last_x"], y=self.controller.pencil["last_y"])
            if self.controller.can_update_mask():
                self.in_edition_image.upd_edition(color=self.controller.pencil["color"])
            if self.in_edition_image.is_valid_mask():
                self.mask_toolsbar.show_bar()
            self.update()

    def b_tag_hovered(self, e:ft.ControlEvent):
        if e.data == "true":
            e.control.data.data.focus()
        else:
            e.control.data.data.blur()

    # METODOS DE ACCION
    def start_edition(self, image:SmImage):
        image.add_canvas(
            cv=ft.canvas.Canvas(
                data="draw",
                expand=True,
                shapes=[],
                on_resize=self.cv_resized,
                content=ft.GestureDetector(
                    on_pan_start=self.gd_pan_started,
                    on_pan_update=self.gd_pan_updated,
                    on_pan_end=self.gd_pan_ended,
                    on_hover=self.gd_hovered,
                    on_tap=self.gd_tapped
                )
            )
        )
        self.in_edition_image = image
        self.controller.in_edition_image = image.controller
        self.config_toolsbar.show_bar()
        self.modes_toolsbar.show_bar()
        self.b_draw.upd(selected=True)
        self.update()
    
    def undo_edition(self):
        self.in_edition_image.undo()
        self.controller.upd_edition_mode(interval=0, drawable=False)
        if self.tagsbar.showed():
            self.tagsbar.clean()
            self.tagsbar.fill([
                SmTagButton(
                    theme=self.theme,
                    tag=tag,
                    content_size=12,
                ) for tag in self.in_edition_image.tags
            ])
        if self.crop_toolsbar.showed():
            self.crop_toolsbar.hide_bar()
        if self.mask_toolsbar.showed():
            self.mask_toolsbar.hide_bar()
        self.update()

    def finish_edition(self):
        self.controller.upd_edition_mode(mode="draw", interval=0, drawable=False)
        self.b_palette.upd(selected=False)
        self.b_thickness.upd(selected=False)
        self.b_draw.upd(selected=False)
        self.b_crop.upd(selected=False)
        self.b_mask.upd(selected=False)
        self.config_toolsbar.hide_bar()
        self.modes_toolsbar.hide_bar()
        if self.palette_toolsbar.showed():
            self.palette_toolsbar.hide_bar()
        if self.palette_toolsbar.showed():
            self.thickness_toolsbar.hide_bar()
        if self.crop_toolsbar.showed():
            self.crop_toolsbar.hide_bar()
            self.in_edition_image.undo()
        if self.mask_toolsbar.showed():
            self.mask_toolsbar.hide_bar()
        if self.tagsbar.showed():
            self.tagsbar.clean()
            self.tagsbar.hide_bar()
        self.in_edition_image = None
        self.controller.in_edition_image = None
        self.update()

    def confirm_edition(self):
        self.in_edition_image.done()
        self.finish_edition()

    def cancel_edition(self):
        self.in_edition_image.clean()
        self.finish_edition()

    def show_tagsbar(self):
        self.tagsbar.fill([
            SmTagButton(
                theme=self.theme,
                tag=tag,
                content_size=12,
            ) for tag in self.in_edition_image.tags
        ])
        self.tagsbar.show_bar()
        self.update()

    def hide_tagsbar(self):
        self.tagsbar.clean()
        self.tagsbar.hide_bar()
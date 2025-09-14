import flet as ft
from calet.calet_theme import ClTheme, ClDarkTheme, ClLightTheme
from calet.calet_bar import ClAppBar, ClMenuBar, ClMenuSection
from calet.calet_button import *
from calet.calet_input import *
from sumet_edition import SmImage, SmImagesViewer, SmImagesEditor
from sumet_report import SmReportsDlg
from sumet_control import SmUserController

class SmLogin(ft.UserControl):

    def __init__(self, theme:ClTheme, allow_session):
        super().__init__()
        self.theme = theme
        self.allow_session = allow_session
    
    def build(self):
        
        # ENCABEZADO DEL LOGIN
        # - titulo de alerta
        self.login_title = ft.Container(
            expand=1,
            padding=ft.padding.only(left=5),
            alignment=ft.alignment.center_left,
            content=ft.Row(
                spacing=10,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Icon(
                        name=ft.icons.LOGIN,
                        color=self.theme.primary,
                        size=24
                    ),
                    ft.Text(
                        value="Autenticación",
                        color=self.theme.font_one,
                        size=20
                    ),
                    ClWinButton(theme=self.theme)
                ]
            )
        )
        # - encabezado
        self.login_header = ft.Container(
            expand=1,
            alignment=ft.alignment.center,
            content=ft.Column(
                spacing=5,
                controls=[
                    self.login_title,
                    ft.Divider(                            
                        thickness=2,
                        height=2,
                        color=self.theme.background_two
                    ),
                ]
            )
        )

        # CUERPO DE LOGIN
        # - mensaje de login
        self.login_msg = ft.Container(
            expand=1,
            padding=ft.padding.only(left=10, right=10),
            alignment=ft.alignment.center,
            content=ft.Container(
                padding=ft.padding.only(left=10, top=1, right=10, bottom=1),
                alignment=ft.alignment.center,
                border_radius=10,
                content=ft.Text(
                    value="Ingresa tu usuario y contraseña para poder continuar",
                    color=self.theme.font_two,
                    text_align=ft.TextAlign.CENTER,
                    size=14
                )
            )
        )
        # - campo de entrada 'nombre de usuario'
        self.tf_username = ClInputField(
            expand=1,
            theme=self.theme,
            label="Usuario",
            max_lines=1
        )
        # - campo de entrada 'contraseña'
        self.tf_password = ClPasswordInput(
            expand=1,
            theme=self.theme,
            label="Contraseña",
            max_lines=1
        )
        # - mensaje de inicio de sesion incorrecto
        self.login_error_msg = ft.Container(
            expand=1,
            padding=ft.padding.only(left=10, right=10),
            alignment=ft.alignment.center,
            content=ft.Container(
                padding=ft.padding.only(left=10, top=1, right=10, bottom=1),
                alignment=ft.alignment.center,
                bgcolor=self.theme.error_block,
                border_radius=10,
                content=ft.Text(
                    value="Usuario y contraseña incorrectos",
                    color=self.theme.error,
                    text_align=ft.TextAlign.CENTER,
                    size=14
                )
            )
        )
        # - cuerpo
        self.row_error = ft.Ref[ft.Row]()
        self.login_body = ft.Container(
            expand=5,
            alignment=ft.alignment.top_center,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        expand=1,
                        controls=[self.login_msg]
                    ),
                    ft.Row(
                        expand=2,
                        controls=[self.tf_username]
                    ),
                    ft.Row(
                        expand=2,
                        controls=[self.tf_password]
                    ),
                    ft.Row(
                        expand=1,
                        visible=False,
                        ref=self.row_error,
                        controls=[self.login_error_msg]
                    )
                ]
            )
        )
        
        # ACCIONES DEL LOGIN
        # - boton 'continuar'
        self.b_login = ClButton(
            expand=2,
            theme=self.theme,
            text="Iniciar sesión",
            action=self.b_login_clicked
        )
        # - lista de acciones
        self.login_actions = ft.Row(
            expand=1,
            spacing=5,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Container(expand=1),
                self.b_login,
                ft.Container(expand=1)
            ]
        )

        # DIALOGO DE LOGIN
        # - dialogo
        self.login_dlg = ft.Container(
            expand=True,
            bgcolor=self.theme.background_one,
            border_radius=15,
            padding=10,
            alignment=ft.alignment.center,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=5,
                color="black",
                blur_style=ft.ShadowBlurStyle.OUTER
            ),
            content=ft.Column(
                controls=[
                    self.login_header,
                    self.login_body,
                    self.login_actions
                ]
            )
        )
        # - capa de dialogo
        self.row_login = ft.Ref[ft.Row]()
        self.dlg_overlay = ft.Container(
            expand=True,
            bgcolor=self.theme.transparent_05,
            blur=5,
            alignment=ft.alignment.center,
            padding=20,
            content=ft.Row(
                expand=True,
                spacing=0,
                controls=[
                    ft.Column(expand=4),
                    ft.Column(
                        expand=4,
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Row(expand=4),
                            ft.Row(
                                ref=self.row_login,
                                expand=6,
                                controls=[self.login_dlg]
                            ),
                            ft.Row(expand=4)
                        ]
                    ),
                    ft.Column(expand=4)
                ]
            )
        )

        return self.dlg_overlay
    
    def b_login_clicked(self, e:ft.TapEvent):

        if self.row_error.current.visible:
            self.row_error.current.visible = False

        user = SmUserController(self.tf_username.field.value, self.tf_password.field.value)
        if user.is_registered():
            self.allow_session(user)
        else:
            self.row_error.current.visible = True
            self.row_login.current.expand = 7
            self.update()

class SmNotification(ft.UserControl):
    
    def __init__(self, theme:ClTheme, notification:str="success", expand:bool=False):

        super().__init__()
        self.theme = theme   
        self.notification = notification
        self.expand = expand
    
    def build(self):

        # ENCABEZADO DE NOTIFICACION
        # - titulo de notificacion
        self.notification_title = ft.Container(
            padding=ft.padding.only(left=5, right=5),
            alignment=ft.alignment.center_left,
            content=ft.Row(
                spacing=5,
                controls=[
                    ft.Icon(
                        name=ft.icons.CIRCLE_NOTIFICATIONS,
                        color="green" if self.notification == "success" else "red",
                        size=24
                    ),
                    ft.Text(
                        value="",
                        color=self.theme.font_one,
                        size=16
                    ),
                    ft.Container(expand=True),
                    ClTextButton(
                        theme=self.theme,
                        icon=ft.icons.CLOSE,
                        action=lambda e: self.dismiss()
                    )
                ]
            )
        )
        # - encabezado
        self.notification_header = ft.Container(
            alignment=ft.alignment.center,
            content=ft.Column(
                spacing=5,
                controls=[
                    self.notification_title,
                    ft.Divider(                            
                        thickness=2,
                        height=2,
                        color=self.theme.background_two
                    ),
                ]
            )
        )

        # CUERPO DE NOTIFICACION
        # - mensaje de notificacion
        self.notification_msg = ft.Container(
            padding=ft.padding.only(left=5, right=5),
            alignment=ft.alignment.center,
            content=ft.Container(
                padding=ft.padding.only(left=10, top=2, right=10, bottom=2),
                alignment=ft.alignment.center_left,
                bgcolor="green,0.1" if self.notification == "success" else "red,0.1",
                border_radius=10,
                content=ft.Text(
                    value="",
                    color="green" if self.notification == "success" else "red",
                    text_align=ft.TextAlign.LEFT,
                    size=14
                )
            )
        )
        # - cuerpo
        self.notification_body = ft.Container(
            alignment=ft.alignment.top_center,
            content=ft.Column(
                spacing=0,
                controls=[self.notification_msg]
            )
        )

        # DIALOGO DE NOTIFICACION
        # - dialogo
        self.notification_dlg = ft.Container(
            bgcolor=self.theme.background_one,
            border_radius=15,
            padding=ft.padding.only(left=5, top=5, right=5, bottom=10),
            margin=20,
            offset=ft.Offset(1.1,0),
            animate_offset=200,
            alignment=ft.alignment.center,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=5,
                color="black",
                blur_style=ft.ShadowBlurStyle.OUTER
            ),
            content=ft.Column(
                controls=[
                    self.notification_header,
                    self.notification_body
                ]
            )
        )
        # - capa trasera de dialogo
        self.notification_background = ft.GestureDetector(
            visible=False,
            on_tap=lambda e: self.dismiss(),
            mouse_cursor=ft.MouseCursor.BASIC
        )
        # - capa de dialogo
        self.notification_overlay = ft.Column(
            alignment=ft.MainAxisAlignment.END,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.Column(expand=22),
                        ft.Column(
                            expand=8,
                            controls=[self.notification_dlg]
                        )
                    ]
                )
            ]
        )
        
        return ft.Stack(
            controls=[
                self.notification_background,
                self.notification_overlay
            ]
        )
    
    # METODOS ASISTENTES
    def notify(self, title:str, text:str, notification:str="success"):
        self.notification_dlg.offset = ft.Offset(0,0)
        self.notification_background.visible = True
        self.notification_title.content.controls[1].value = title
        self.notification_msg.content.content.value = text
        self.notification_title.content.controls[0].color = "green" if notification == "success" else "red"
        self.notification_msg.content.bgcolor = "green,0.1" if notification == "success" else "red,0.1"
        self.notification_msg.content.content.color = "green" if notification == "success" else "red"
        self.update()
    
    def dismiss(self):
        self.notification_dlg.offset = ft.Offset(1.1,0)
        self.notification_background.visible = False
        self.update()

class SuMetApp(ft.UserControl):
    
    def __init__(self):
        """Crea una instancia de la app. Esta se encarga de manejar todo
        el flujo principal del programa."""

        super().__init__()
        self.theme = ClTheme(on_light=ClLightTheme(), on_dark=ClDarkTheme(), mode="dark")
    
    def build(self):

        # BARRA DE TITULO DE LA APP
        # - boton "buscar imagen"
        self.b_search_images = ClTextButton(
            theme=self.theme,
            icon=ft.icons.IMAGE_SEARCH_OUTLINED,
            hover_icon=ft.icons.IMAGE_SEARCH,
            content_size=12,
            width=40,
            action=self.b_search_images_clicked
        )
        # - boton "historial de informes"
        self.b_reports_history = ClTextButton(
            theme=self.theme,
            text="Historial de informes",
            icon=ft.icons.HISTORY_ROUNDED,
            content_size=12,
            action=self.b_reports_history_clicked
        )
        # - barra
        self.app_bar = ClAppBar(
            theme=self.theme,
            title="SuMetApp",
            content_size=14,
            left_actions=[self.b_search_images, self.b_reports_history],
            win_actions=[
                ClWinButton(
                    theme=self.theme,
                    winaction="minimize"
                ),
                ClWinButton(
                    theme=self.theme,
                    winaction="close"
                )
            ],
        )

        # BARRA DE MENU
        # - boton 'exportar todas las imagenes'
        self.b_export_all = ClOptionButton(
            theme=self.theme,
            text="Exportar todas",
            icon=ft.icons.DOWNLOAD_ROUNDED,
            content_size=12,
            height=30,
            action=self.b_export_all_clicked
        )
        # - boton 'exportar imagenes'
        self.b_export = ClMenuButton(
            theme=self.theme,
            main_button=ClTextButton(
                theme=self.theme,
                text="Exportar",
                icon=ft.icons.DOWNLOAD_ROUNDED,
                content_size=12,
                action=self.b_export_clicked
            ),
            options=[self.b_export_all]
        )
        # - boton 'descartar todas las imagenes'
        self.b_discard_all = ClOptionButton(
            theme=self.theme,
            text="Descartar todas",
            icon=ft.icons.DELETE,
            content_size=12,
            height=30,
            action=self.b_discard_all_clicked
        )
        # - boton 'descartar imagen'
        self.b_discard = ClMenuButton(
            theme=self.theme,
            main_button=ClTextButton(
                theme=self.theme,
                text="Descartar",
                icon=ft.icons.DELETE,
                content_size=12,
                action=self.b_discard_clicked
            ),
            options=[self.b_discard_all]
        )
        # - boton 'editar imagen'
        self.b_edit = ClTextButton(
            theme=self.theme,
            text="Editar",
            icon=ft.icons.EDIT,
            content_size=12,
            action=self.b_edit_clicked
        )
        # - boton 'generar informe de imagenes editadas'
        self.b_report = ClTextButton(
            theme=self.theme,
            text="Generar informe",
            icon=ft.icons.STICKY_NOTE_2_ROUNDED,
            content_size=12,
            action=self.b_report_clicked
        )
        # - barra de menu
        self.app_menu_bar = ClMenuBar(
            theme=self.theme,
            bar_size=0,
            defined=True,
            sections=[
                ClMenuSection(
                    theme=self.theme,
                    actions=[[self.b_export],[self.b_discard]]
                ),
                ClMenuSection(
                    theme=self.theme,
                    actions=[[self.b_edit]]
                ),
                ClMenuSection(
                    theme=self.theme,
                    actions=[[self.b_report]]
                )
            ]
        )

        # BARRA DE MENU DEL MODO EDICION
        # - boton 'deshacer edicion'
        self.b_undo_edition = ClTextButton(
            theme=self.theme,
            icon=ft.icons.UNDO,
            content_size=12,
            width=30,
            action=self.b_undo_edition_clicked
        )
        # - boton 'confirmar ediciones'
        self.b_confirm_editions = ClTextButton(
            theme=self.theme,
            text="Terminar ediciones",
            icon=ft.icons.CHECK,
            content_size=12,
            action=self.b_confirm_editions_clicked
        )
        # - boton 'cancelar ediciones'
        self.b_cancel_editions = ClTextButton(
            theme=self.theme,
            text="Cancelar ediciones",
            icon=ft.icons.CANCEL_OUTLINED,
            content_size=12,
            action=self.b_cancel_editions_clicked
        )
        # - boton 'ver histograma'
        self.b_histogram = ClTextButton(
            theme=self.theme,
            text="Histograma",
            icon=ft.icons.BAR_CHART,
            content_size=12,
            action=self.b_histogram_clicked
        )
        # - boton 'ver etiquetas'
        self.b_tags = ClSelectButton(
            theme=self.theme,
            text="Etiquetas",
            icon=ft.icons.SELL,
            content_size=12,
            action=self.b_tags_clicked
        )
        # - barra de menu de la app para el modo edicion
        self.edition_menu_bar = ClMenuBar(
            theme=self.theme,
            bar_size=0,
            defined=True,
            sections=[
                ClMenuSection(
                    theme=self.theme,
                    actions=[[self.b_undo_edition]]
                ),
                ClMenuSection(
                    theme=self.theme,
                    actions=[[self.b_confirm_editions],[self.b_cancel_editions]]
                )
            ],
            right_actions=[self.b_histogram, self.b_tags]
        )
        
        # SECCION ABIERTA DE LA APP
        # - seccion abierta
        self.app_section = SmMainSection(self.theme, self.b_search_images_clicked)

        # APLICACION
        # - contenido de capa principal
        self.main_overlay_content = ft.Container(
            expand=True,
            bgcolor=self.theme.background_one,
            content=ft.Column(
                spacing=0,
                controls=[self.app_menu_bar, self.edition_menu_bar, self.app_section]
            )
        )
        # - capa principal
        self.main_overlay = ft.Container(
            expand=True,
            content=ft.Column(
                spacing=0,
                controls=[
                    self.app_bar,
                    self.main_overlay_content
                ]
            )
        )
        # - capa de notificaciones
        self.notifications_overlay = SmNotification(
            theme=self.theme
        )
        # - capa del login
        self.login_overlay = SmLogin(
            theme=self.theme,
            allow_session=self.allow_session
        )
        # - app
        self.app = ft.Stack(
            expand=True,
            controls=[
                self.main_overlay,
                self.login_overlay,
                self.notifications_overlay
            ]
        )

        return self.app
    
    # METODOS MANEJADORES DE EVENTOS
    def b_search_images_clicked(self, e:ft.TapEvent):
        self.fpk_dialog = ft.FilePicker(
            on_result=self.fpk_img_selector_resolved
        )
        self.page.overlay.append(self.fpk_dialog)
        self.page.update()
        self.fpk_dialog.pick_files(
            dialog_title="Selecciona una o varias fotos para trabajar...",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=True
        )
    
    def fpk_img_selector_resolved(self, e:ft.FilePickerResultEvent):
        if e.files is not None:
            images = [SmImage(file.name, file.path, self.user) for file in e.files]
            if isinstance(self.app_section, SmMainSection):
                self.app_section = SmImagesSection(
                    theme=self.theme,
                    images=images,
                    upd_app=self.upd_app,
                    notify=self.notifications_overlay.notify
                )
                self.main_overlay_content.content.controls[-1] = self.app_section
                self.app_menu_bar.upd(bar_size=40)
                self.app_bar.upd(title=f"SuMetApp - {images[0].controller.name}")
            elif isinstance(self.app_section, SmImagesSection):
                self.app_section.viewer.add_images(images)
            self.update()
        self.page.overlay.remove(self.fpk_dialog)
        self.page.update()
    
    def b_reports_history_clicked(self, e:ft.ControlEvent):
        dlg = SmReportsDlg(
            theme=self.theme,
            open_dialog=self.open_dialog,
            close_dialog=self.close_dialog,
            notify=self.notifications_overlay.notify,
            user=self.user
        )
        self.open_dialog(dlg)

    def b_export_clicked(self, e:ft.TapEvent):
        self.fpk_dialog = ft.FilePicker(on_result=self.fpk_export_resolved)
        self.page.overlay.append(self.fpk_dialog)
        self.page.update()
        self.fpk_dialog.save_file(
            dialog_title="Selecciona una carpeta para guardar la imagen...",
            file_name=self.app_section.viewer.showed_image().controller.name,
            file_type=ft.FilePickerFileType.IMAGE,
            allowed_extensions=["png"]
        )
    
    def fpk_export_resolved(self, e:ft.FilePickerResultEvent):
        if e.path is not None:
            self.app_section.viewer.showed_image().controller.save_img(saving_path=e.path)
            self.notifications_overlay.notify(
                title="Exportación exitosa",
                text="La imagen se exportó satisfactoriamente."
            )
        self.page.overlay.remove(self.fpk_dialog)
        self.page.update()

    def b_export_all_clicked(self, e:ft.TapEvent):
        self.fpk_dialog = ft.FilePicker(on_result=self.fpk_export_all_resolved)
        self.page.overlay.append(self.fpk_dialog)
        self.page.update()
        self.fpk_dialog.get_directory_path(
            dialog_title="Selecciona una carpeta para guardar las imágenes..."
        )
    
    def fpk_export_all_resolved(self, e:ft.TapEvent):
        if e.path is not None:
            for img in self.app_section.viewer.images:
                img.controller.save_img(saving_path=f"{e.path}/{img.controller.name}")
            self.notifications_overlay.notify(
                title="Exportación exitosa",
                text="Las imágenes se exportaron satisfactoriamente"
            )
        self.page.overlay.remove(self.fpk_dialog)
        self.page.update()

    def b_discard_clicked(self, e:ft.TapEvent):
        self.app_section.viewer.discard_images()
        if not self.app_section.viewer.controller.has_images():
            self.app_section = SmMainSection(
                theme=self.theme,
                search_action=self.b_search_images_clicked
            )
            self.main_overlay_content.content.controls[-1] = self.app_section
            self.app_menu_bar.upd(bar_size=0)
            self.app_bar.upd(title="SuMetApp")
        self.update()
    
    def b_discard_all_clicked(self, e:ft.TapEvent):
        self.app_section.viewer.discard_images(all=True)
        self.app_section = SmMainSection(
            theme=self.theme,
            search_action=self.b_search_images_clicked
        )
        self.main_overlay_content.content.controls[-1] = self.app_section
        self.app_menu_bar.upd(bar_size=0)
        self.app_bar.upd(title="SuMetApp")
        self.update()

    def b_edit_clicked(self, e:ft.TapEvent):
        self.app_menu_bar.upd(bar_size=0)
        self.edition_menu_bar.upd(bar_size=40)
        self.app_section.viewer.lock_carrousel()
        self.app_section.editor.start_edition(self.app_section.viewer.showed_image())
        self.b_search_images.visible = False
        self.b_search_images.update()
        self.update()

    def b_report_clicked(self, e:ft.ControlEvent):
        dlg = SmReportsDlg(
            theme=self.theme,
            images=self.app_section.viewer.images,
            open_dialog=self.open_dialog,
            close_dialog=self.close_dialog,
            notify=self.notifications_overlay.notify,
            user=self.user
        )
        self.open_dialog(dlg)

    def b_undo_edition_clicked(self, e:ft.TapEvent):
        self.app_section.editor.undo_edition()

    def b_confirm_editions_clicked(self, e:ft.TapEvent):
        self.app_menu_bar.upd(bar_size=40)
        self.edition_menu_bar.upd(bar_size=0)
        self.b_tags.upd(selected=False)
        self.app_section.editor.confirm_edition()
        self.app_section.viewer.unlock_carrousel()
        self.b_search_images.visible = True
        self.b_search_images.update()
        self.update()
    
    def b_cancel_editions_clicked(self, e:ft.TapEvent):
        self.app_menu_bar.upd(bar_size=40)
        self.edition_menu_bar.upd(bar_size=0)
        self.app_section.editor.cancel_edition()
        self.app_section.viewer.unlock_carrousel()
        self.b_search_images.visible = True
        self.b_search_images.update()
        self.update()

    def b_histogram_clicked(self, e:ft.TapEvent):
        self.app_section.viewer.showed_image().show_histogram()

    def b_tags_clicked(self, e:ft.TapEvent):
        if self.b_tags.selected:
            self.app_section.editor.show_tagsbar()
        else:
            self.app_section.editor.hide_tagsbar()

    # METODOS DE ACCION
    def allow_session(self, user:SmUserController):
        self.user = user
        self.app.controls.remove(self.login_overlay)
        self.notifications_overlay.notify(
            title="Autenticado",
            text="Inicio de sesión exitoso.",
            notification="success"
        )
        self.update()

    def upd_app(self, title:str=None):
        
        if title is not None:
            self.app_bar.upd(title=title)
        self.update()

    def open_dialog(self, dlg):
        self.app.controls.insert(-1, dlg)
        self.update()
    
    def close_dialog(self, dlg):
        self.app.controls.remove(dlg)
        self.update()

class SmSection(ft.UserControl):
    
    def __init__(self, theme:ClTheme):

        super().__init__()
        self.theme = theme
        self.expand = True
    
    def build(self):

        # SECCION
        self.section = ft.Container(
            bgcolor=self.theme.background_two,
            border_radius=10,
            margin=5,
            padding=5,
            alignment=ft.alignment.center
        )

        return self.section

class SmMainSection(SmSection):

    def __init__(self, theme:ClTheme, search_action):
        super().__init__(theme)
        self.search_action = search_action
    
    def build(self):

        super().build()

        # CONTENIDO DE LA SECCION PRINCIPALS
        # - boton de acceso directo a 'buscar imagenes'
        self.b_search_images = ClTextButton(
            theme=self.theme,
            text="Busca una imagen para comenzar...",
            icon=ft.icons.IMAGE_SEARCH_OUTLINED,
            content_size=20,
            content_padding=10,
            radius=10,
            action=self.search_action
        )
        # - seccion
        self.section.content = ft.Row(
            spacing=0,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Column(expand=True),
                self.b_search_images,
                ft.Column(expand=True)
            ]
        )

        return self.section

class SmImagesSection(SmSection):

    def __init__(self, theme:ClTheme, images:list[SmImage], upd_app, notify):
        super().__init__(theme)
        self.images = images
        self.upd_app = upd_app
        self.notify = notify

    def build(self):

        super().build()

        # CONTENIDO DE LA SECCION DE IMAGENES
        # - visor de fotos
        self.viewer = SmImagesViewer(
            theme=self.theme, 
            images=self.images, 
            upd_app=self.upd_app
        )
        # - editor
        self.editor = SmImagesEditor(
            theme=self.theme, 
            notify=self.notify
        )
        # - seccion
        self.section.content = ft.Stack(
            controls=[
                self.viewer,
                self.editor
            ]
        )

        return self.section
    

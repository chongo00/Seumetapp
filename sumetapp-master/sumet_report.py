import flet as ft
from calet.calet_theme import ClTheme
from calet.calet_button import ClToggleButton, ClButton, ClCancelButton, ClCheck
from sumet_edition import SmImage
from sumet_control import SmUserController, SmReportsController

class SmAlert(ft.UserControl):

    def __init__(self, theme:ClTheme, close_dlg, title, msg, important:str=None, data=None, 
                 confirm_action=None, alert="warning"):
        
        super().__init__()
        self.theme = theme
        self.close_dlg = close_dlg
        self.title = title
        self.msg = msg
        self.important = important
        self.data = data
        self.confirm_action = confirm_action
        self.alert = alert
    
    def build(self):
        
        # ENCABEZADO DE ALERTA
        # - titulo de alerta
        self.alert_title = ft.Container(
            padding=ft.padding.only(left=5),
            alignment=ft.alignment.center_left,
            content=ft.Row(
                spacing=5,
                controls=[
                    ft.Icon(
                        name={
                            "info": ft.icons.INFO_ROUNDED,
                            "warning": ft.icons.WARNING_ROUNDED,
                            "error": ft.icons.ERROR_ROUNDED
                        }[self.alert],
                        color={
                            "info": self.theme.primary,
                            "warning": "yellow",
                            "error": "red"
                        }[self.alert],
                        size=24
                    ),
                    ft.Text(
                        expand=True,
                        value=self.title,
                        color=self.theme.font_one,
                        size=20,
                        text_align=ft.TextAlign.CENTER
                    ),
                    ClCancelButton(
                        width=30,
                        height=30,
                        theme=self.theme,
                        icon=ft.icons.CLOSE,
                        content_size=14,
                        action=lambda e: self.close_dlg(self),
                    )
                ]
            )
        )
        # - encabezado
        self.alert_header = ft.Container(
            alignment=ft.alignment.center,
            content=ft.Column(
                controls=[
                    self.alert_title,
                    ft.Divider(                            
                        thickness=2,
                        height=2,
                        color=self.theme.background_two
                    ),
                ]
            )
        )
        
        # CUERPO DE ALERTA
        # - mensaje de alerta
        self.alert_msg = ft.Container(
            padding=10,
            alignment=ft.alignment.center,
            content=ft.Text(
                value=self.msg,
                color=self.theme.font_one,
                text_align=ft.TextAlign.CENTER,
                size=16
            )
        )
        # - nota importante sobre la alerta
        self.alert_important = ft.Container(
            padding=ft.padding.only(left=10, top=5, right=10, bottom=5),
            alignment=ft.alignment.center,
            content=ft.Container(
                padding=ft.padding.only(left=10, top=1, right=10, bottom=1),
                alignment=ft.alignment.center,
                bgcolor={
                    "info": self.theme.primary_block,
                    "warning": "yellow,0.1",
                    "error": "red,0.1"
                }[self.alert],
                border_radius=10,
                content=ft.Text(
                    value=self.important,
                    color={
                        "info": self.theme.primary,
                        "warning": "yellow",
                        "error": "red"
                    }[self.alert],
                    text_align=ft.TextAlign.CENTER,
                    size=12
                )
            )
        )
        # - cuerpo
        self.alert_body = ft.Container(
            alignment=ft.alignment.top_center,
            content=ft.Column(
                spacing=0,
                controls=[
                    self.alert_msg,
                    self.alert_important
                ] if self.important is not None else [self.alert_msg]
            )
        )

        # ACCIONES DE LA ALERTA
        # - boton 'confirmar'
        self.b_confirm = ClButton(
            expand=1,
            data=self,
            theme=self.theme,
            text="Confirmar" if self.alert == "warning" else "OK",
            action=self.confirm_action if self.alert == "warning" else lambda e: self.close_dlg(self)
        )
        # - boton 'cancelar'
        self.b_cancel = ClButton(
            expand=1,
            theme=self.theme,
            text="Cancelar",
            primary_ascpect=False,
            action=lambda e: self.close_dlg(self)
        )
        # - lista de acciones
        self.alert_actions = ft.Row(
            height=40,
            spacing=5,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Container(expand=1),
                self.b_confirm,
                self.b_cancel,
                ft.Container(expand=1)
            ] if self.alert == "warning" else [
                ft.Container(expand=2),
                self.b_confirm,
                ft.Container(expand=2)
            ]
        )

        # DIALOGO DE ALERTA
        # - dialogo
        self.alert_dlg = ft.Container(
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
                    self.alert_header,
                    self.alert_body,
                    self.alert_actions
                ]
            )
        )
        # capa del dialogo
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
                        controls=[
                            ft.Row(expand=True),
                            ft.Row(controls=[self.alert_dlg]),
                            ft.Row(expand=True),
                        ]
                    ),
                    ft.Column(expand=4)
                ]
            )
        )

        return self.dlg_overlay

class SmImageReport(ft.UserControl):

    def __init__(self, theme:ClTheme, image_name:str, image_results:list[dict], image_index:int, fn_item_selection_change, 
                 image_b64:str=None, image_size:list[int]=None):
        super().__init__()
        self.theme = theme
        self.image_name = image_name
        self.image_results = image_results
        self.image_index = image_index
        self.image_b64 = image_b64
        self.image_size = image_size
        self.fn_item_selection_change = fn_item_selection_change

    def build(self):

        # ENCABEZADO DE INFORME DE IMAGEN
        # - texto del encabezado
        str_span = "sin resultados"
        if self.image_results:
            str_span = f"{len(self.image_results)} granos analizados" if len(self.image_results) > 1 else "1 grano analizado"
        self.txt_header = ft.Text(
            value=f"{self.image_name}:  ",
            color=self.theme.font_two,
            text_align=ft.TextAlign.LEFT,
            weight=ft.FontWeight.BOLD,
            size=14,
            spans=[
                ft.TextSpan(
                    text=str_span,
                    style=ft.TextStyle(
                        weight=ft.FontWeight.NORMAL
                    )
                )
            ]
        )
        # - checkbox de marca para guardar
        self.chb_select = ClCheck(
            theme=self.theme,
            activated_action=lambda e: self.fn_item_selection_change(changed_to="true"),
            deactivated_action=lambda e: self.fn_item_selection_change(changed_to="false")
        )
        self.chb_select.visible = False
        # - texto de consejo para expansion
        self.txt_toggle_tip = ft.Text(
            value="Más detalles",
            color=self.theme.font_one,
            text_align=ft.TextAlign.RIGHT,
            size=12
        )
        # - boton de expansion
        self.b_toggle = ClToggleButton(
            theme=self.theme,
            width=30,
            height=30,
            action=self.b_toggle_clicked
        )
        # - contenedor del encabezado
        self.c_header = ft.Container(
            expand=True,
            bgcolor=self.theme.transparent,
            padding=10,
            alignment=ft.alignment.center_left,
            on_click=self.c_header_clicked if self.image_results else None,
            on_hover=self.c_header_hovered if self.image_results else None,
            content=ft.Row(
                expand=True,
                controls=[
                    self.txt_header,
                    ft.Container(expand=True),
                    self.chb_select,
                    self.txt_toggle_tip,
                    self.b_toggle,
                ] if self.image_results else [self.txt_header]
            )
        )

        # BLOQUE DE RESULTADOS DEL ANALISIS DE LA IMAGEN
        # - imagen analizada
        if self.image_b64 is not None:
            self.row_analized_image = ft.Row(
                spacing=0,
                controls=[
                    ft.Container(
                        width=self.image_size[0]/2,
                        height=self.image_size[1]/2,
                        alignment=ft.alignment.center,
                        image_src_base64=self.image_b64,
                        image_fit=ft.ImageFit.CONTAIN
                    ),
                ]
            )
        # - lista de resultados
        self.results = [ft.Text(
            value=f"- {result['tag']}:  ",
            color=self.theme.font_one,
            text_align=ft.TextAlign.LEFT,
            spans=[
                ft.TextSpan(
                    text=f"{result['pxls']} píxeles",
                    style=ft.TextStyle(color=self.theme.font_one)
                )
            ]
        ) for result in self.image_results]
        # - bloque de cita para precision del analisis
        self.row_report_precision = ft.Row(
            height=30, 
            spacing=0, 
            controls=[
                ft.Container(
                    width=5, 
                    bgcolor=self.theme.font_two,
                    border_radius=ft.border_radius.only(top_left=5, bottom_left=5)
                ),
                ft.Container(
                    expand=True,
                    alignment=ft.alignment.center_left,
                    padding=5,
                    bgcolor=self.theme.transparent_05,
                    border_radius=ft.border_radius.only(top_right=5, bottom_right=5),
                    content=ft.Text(
                        value="Precisión del análisis: Humana",
                        color=self.theme.font_one,
                        size=14
                    )
                )
            ]
        )
        # - contenedor de resultados
        self.c_report_results = ft.Container(
            expand=True,
            bgcolor=self.theme.transparent,
            padding=10,
            alignment=ft.alignment.center_left,
            border=ft.border.only(top=ft.BorderSide(width=2, color=self.theme.background_two)),
            content=ft.Column(
                spacing=5,
                controls=self.results + [self.row_report_precision] if self.image_b64 is None else
                    [self.row_analized_image] + self.results + [self.row_report_precision]
            )
        )
        
        # INFORME DE IMAGEN
        # - contenedor del informe
        self.c_report = ft.Container(
            bgcolor=self.theme.transparent_05,
            alignment=ft.alignment.center,
            border_radius=5,
            content=ft.Column(
                controls=[
                    ft.Row(controls=[self.c_header]),
                    ft.Row(visible=False, controls=[self.c_report_results])
                ] if self.image_results else [
                    ft.Row(controls=[self.c_header])
                ]
            )
        )

        return self.c_report
      
    # METODOS MANEJADORES DE EVENTOS
    def c_header_hovered(self, e:ft.ControlEvent):
        self.c_header.bgcolor = self.theme.transparent_05 if e.data == "true" else self.theme.transparent
        self.update()

    def c_header_clicked(self, e:ft.TapEvent):
        self.b_toggle.upd(selected=not self.b_toggle.selected)
        self.c_report.content.controls[1].visible = True if self.b_toggle.selected else False
        self.update()

    def b_toggle_clicked(self, e:ft.TapEvent):
        self.c_report.content.controls[1].visible = True if self.b_toggle.selected else False
        self.update()

    # METODOS DE ACCION
    def is_selected(self):
        if self.image_results:
            return self.chb_select.value
        return False
        
    def upd_selection(self, selection_mode:bool=None, selection_value:str=None):
        if self.image_results:
            if selection_mode is not None:
                self.chb_select.visible = selection_mode
                self.chb_select.update()
            if selection_value is not None:
                self.chb_select.upd(value=selection_value)
            self.update()

class SmReportsHistory(ft.UserControl):

    def __init__(self, theme:ClTheme, width:float, reports:list[dict], fn_display_report_details, 
                 fn_show_deletion_confirmation):
        super().__init__()
        self.width = width
        self.theme = theme
        self.reports = reports
        self.fn_display_report_details = fn_display_report_details
        self.fn_show_deletion_confirmation = fn_show_deletion_confirmation

    def build(self):

        # CONTENIDO DEL HISTORIAL
        # - columnas
        cell_width = self.width-95
        self.cols = [ft.DataColumn(
            label=ft.Container(
                width=cell_width/4,
                padding=5,
                alignment=ft.alignment.center_left,
                content=ft.Text(
                    value=col_name,
                    color=self.theme.font_two,
                    size=14,
                    weight=ft.FontWeight.BOLD
                )
            )
        ) for col_name in ["Informe","Fecha de registro","Técnico","Imágenes analizadas"]] + [
            ft.DataColumn(
                label=ft.Container(
                    width=85,
                    padding=5,
                    alignment=ft.alignment.center_left,
                    content=ft.Text(
                        value="",
                        color=self.theme.font_two,
                        size=14,
                        weight=ft.FontWeight.BOLD
                    )
                )
            )
        ]
        # - filas
        self.rows = [ft.DataRow(
            color=self.theme.transparent_05 if i%2 == 0 else self.theme.transparent_1,
            cells=[ft.DataCell(
                content=ft.Container(
                    padding=5,
                    alignment=ft.alignment.center_left,
                    content=ft.Text(
                        value=report_data if col != "rep_date" else report_data.date(),
                        color=self.theme.font_one,
                        size=14,
                    )
                )
            ) for col, report_data in self.reports[i].items()] + [ft.DataCell(
                content=ft.Container(
                    padding=5,
                    alignment=ft.alignment.center_left,
                    content=ft.Row(
                        spacing=5,
                        controls=[
                            # boton 'ver detalles' del historial
                            ft.Tooltip(
                                message="Detalles del informe",
                                gradient=ft.LinearGradient(
                                    colors=[ft.colors.with_opacity(0.5, "white"), ft.colors.with_opacity(0.5, self.theme.primary)]
                                ),
                                padding=5,
                                border_radius=5,
                                text_align=ft.TextAlign.CENTER,
                                text_style=ft.TextStyle(color=self.theme.font_three, size=14),
                                wait_duration=200,
                                content=ClButton(
                                    width=40,
                                    theme=self.theme,
                                    icon=ft.icons.VISIBILITY_ROUNDED,
                                    content_size=12,
                                    data=i,
                                    action=self.b_report_details_clicked
                                )
                            ),
                            # - boton 'eliminar informe' del historial
                            ft.Tooltip(
                                message="Eliminar informe",
                                gradient=ft.LinearGradient(
                                    colors=[ft.colors.with_opacity(0.5, "white"), ft.colors.with_opacity(0.5, "red")]
                                ),
                                padding=5,
                                border_radius=5,
                                text_align=ft.TextAlign.CENTER,
                                text_style=ft.TextStyle(color=self.theme.font_three, size=14),
                                wait_duration=200,
                                content=ClCancelButton(
                                    width=40,
                                    theme=self.theme,
                                    icon=ft.icons.DELETE_ROUNDED,
                                    content_size=12,
                                    data=i,
                                    action=lambda e: self.fn_show_deletion_confirmation(i)
                                )
                            )
                        ]
                    )
                )
            )]
        ) for i in range(len(self.reports))]
        
        # HISTORIAL
        # - tabla de historial
        self.history_table = ft.DataTable(
            columns=self.cols,
            rows=self.rows,
            column_spacing=0,
            horizontal_margin=0,
            heading_row_color=self.theme.transparent_1,
            heading_row_height=40,
            data_row_min_height=40,
            data_row_max_height=40,
            vertical_lines=ft.BorderSide(width=1, color=self.theme.divider),
            horizontal_lines=ft.BorderSide(width=1, color=self.theme.divider)
        )

        return ft.Container(
            border_radius=5,
            alignment=ft.alignment.center,
            content=self.history_table if self.reports else ft.Column(
                spacing=5,
                controls=[
                    self.history_table,
                    ft.Row(controls=[
                        ft.Container(
                            bgcolor=self.theme.error_block,
                            alignment=ft.alignment.center,
                            padding=ft.padding.only(left=10, top=2, right=10, bottom=2),
                            border_radius=5,
                            content=ft.Text(
                                value="No se encontraron informes registrados en la base de datos.",
                                color=self.theme.error,
                                size=14,
                                text_align=ft.TextAlign.CENTER
                            )
                        )
                    ])
                ]
            )
        )

    # HANDLERS
    def b_report_details_clicked(self, e:ft.ControlEvent):
        self.fn_display_report_details(e.control.data.data)

class SmReportsDlg(ft.UserControl):

    def __init__(self, theme:ClTheme, open_dialog, close_dialog, notify, user:SmUserController, images:list[SmImage]=None):
        super().__init__()
        self.theme = theme
        self.open_dialog = open_dialog
        self.close_dialog = close_dialog
        self.notify = notify
        self.images = images
        self.content_view = "current_report" if images is not None else "history"
        self.current_report = None
        self.reports_history = None
        self.controller = SmReportsController(user)

    def build(self):
        
        # ENCABEZADO DEL DIALOGO DE INFORMES
        # - titulo del encabezado
        self.txt_dlg_title = ft.Text(
            value="Historial de informes" if self.content_view == "history" else "Resultados del análisis actual",
            color=self.theme.font_one,
            size=20
        )
        # - checkbox 'seleccionar todos'
        self.chb_select_all = ClCheck(
            theme=self.theme,
            label="Seleccionar todos",
            activated_action=self.chb_select_all_activated,
            deactivated_action=self.chb_select_all_deactivated
        )
        self.chb_select_all.visible = False
        # - boton 'cerrar'
        self.b_close_dialog = ClCancelButton(
            theme=self.theme,
            icon=ft.icons.CLOSE,
            width=30,
            height=30,
            action=lambda e: self.close_dialog(self)
        )
        # - encabezado del dialogo
        self.dlg_header = ft.Container(
            expand=1,
            padding=ft.padding.only(left=5),
            alignment=ft.alignment.center_left,
            content=ft.Row(
                expand=True,
                controls=[
                    self.txt_dlg_title,
                    ft.Container(expand=True),
                    self.chb_select_all,
                    self.b_close_dialog
                ]
            )
        )
        
        # CUERPO DEL DIALOGO DE INFORMES
        if self.content_view == "current_report":
            # - informe actual
            self.current_report = [
                SmImageReport(
                    theme=self.theme, 
                    image_name=self.images[i].controller.name,
                    image_results=self.images[i].controller.analize(),
                    image_index=i,
                    fn_item_selection_change=self.item_selection_changed
                ) for i in range(len(self.images))
            ]
        # - contenedor del contenido del dialogo
        self.dlg_content = ft.Container(
            expand=10,
            bgcolor=self.theme.transparent_05,
            border_radius=10,
            padding=10,
            alignment=ft.alignment.top_center,
            content=ft.Column(
                spacing=10,
                scroll=ft.ScrollMode.ADAPTIVE,
                controls=[] if self.content_view == "history" else self.current_report
            )
        )

        # ACCIONES DEL DIALOGO DE INFORMES
        if self.content_view == "current_report":
            # - boton 'guardar' informe actual
            self.b_save_report = ClButton(
                theme=self.theme,
                text="Guardar",
                icon=ft.icons.SAVE,
                content_size=14,
                action=self.b_save_report_clicked
            )
            self.b_save_report.visible = False
            for image_report in self.current_report:
                if image_report.image_results:
                    self.b_save_report.visible = True
                    break
            # - boton 'solo guardar' informe actual
            self.b_only_save_report = ClButton(
                theme=self.theme,
                text="Guardar",
                icon=ft.icons.SAVE,
                content_padding=10,
                content_size=14,
                action=self.b_only_save_report_clicked
            )
            self.b_only_save_report.visible = False
            # - boton 'guardar y exportar' informe actual
            self.b_save_export_report = ClButton(
                theme=self.theme,
                text="Guardar y exportar",
                icon=ft.icons.SAVE,
                content_size=14,
                primary_ascpect=False,
                action=self.b_save_export_report_clicked
            )
            self.b_save_export_report.visible = False
            # - boton 'cancelar guardado' de informe actual
            self.b_cancel_save_report = ClCancelButton(
                theme=self.theme,
                text="Cancelar",
                icon=ft.icons.CANCEL,
                content_size=14,
                action=self.b_cancel_save_report_clicked
            )
            self.b_cancel_save_report.visible = False
            # - boton 'ver historial de informes'
            self.b_show_history = ClButton(
                theme=self.theme,
                text="Ver historial",
                icon=ft.icons.HISTORY_ROUNDED,
                content_padding=10,
                content_size=14,
                action=self.b_show_history_clicked
            )
        # - boton 'atras' del dialogo de informes
        self.b_back = ClButton(
            theme=self.theme,
            text="Atrás",
            icon=ft.icons.EXIT_TO_APP,
            primary_ascpect=False,
            content_padding=10,
            content_size=14,
            action=self.b_back_clicked
        )
        # - lista de acciones
        self.dlg_actions = ft.Row(
            expand=1,
            spacing=5,
            controls=[
                ft.Container(expand=True), 
                self.b_back
            ] if self.content_view == "history" else [
                ft.Container(expand=True),
                self.b_show_history,
                self.b_save_report,
                self.b_back,
                self.b_only_save_report,
                self.b_save_export_report,
                self.b_cancel_save_report
            ]
        )

        # DIALOGO DEL INFORME
        # - dialogo
        self.dlg = ft.Container(
            expand=True,
            bgcolor=self.theme.background_two,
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
                    self.dlg_header,
                    ft.canvas.Canvas(
                        expand=10,
                        on_resize=self.cv_content_resized,
                        content=self.dlg_content
                    ),
                    self.dlg_actions
                ]
            )
        )
        # capa del dialogo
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
                    ft.Column(expand=1),
                    ft.Column(
                        expand=8,
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Row(expand=1),
                            ft.Row(
                                expand=8,
                                controls=[self.dlg]
                            ),
                            ft.Row(expand=1)
                        ]
                    ),
                    ft.Column(expand=1)
                ]
            )
        )

        return self.dlg_overlay

    # METODOS MANEJADORES DE EVENTOS
    def cv_content_resized(self, e:ft.canvas.CanvasResizeEvent):
        self.content_width = e.width-20
        if self.content_view == "history":
            self.display_reports_history()

    def b_back_clicked(self, e:ft.ControlEvent):
        if self.content_view == "current_report":
            self.close_dialog(self)
        elif self.content_view == "history":
            if self.current_report is not None:
                self.upd_view("current_report")
            else:
                self.close_dialog(self)
        elif self.content_view == "report_details":
            self.upd_view("history")

    def b_save_report_clicked(self, e:ft.ControlEvent):
        self.saving(True)

    def b_only_save_report_clicked(self, e:ft.ControlEvent):
        if self.has_selected:
            report_id = self.controller.save_report()
            for image_report in self.current_report:
                if image_report.is_selected():
                    self.images[image_report.image_index].controller.save_report_results(report_id)
            self.notify(
                title="Guardado exitoso",
                text="El Informe se ha guardado correctamente en la base de datos.",
                notification="success"
            )
            self.saving(False)
        else:
            self.open_dialog(SmAlert(
                theme=self.theme,
                title="INFORMACIÓN",
                msg="No hay imágenes seleccionadas para incluir en el informe.",
                important="Debe seleccionar al menos una imagen analizada para poder registrar un nuevo informe de análisis.",
                alert="info",
                close_dlg=self.close_dialog
            ))
            
    def b_save_export_report_clicked(self, e:ft.ControlEvent):
        if self.has_selected:
            self.fpk_dialog = ft.FilePicker(on_result=self.fpk_save_report_resolved)
            self.page.overlay.append(self.fpk_dialog)
            self.page.update()
            self.fpk_dialog.save_file(
                dialog_title="Selecciona la carpeta en que se guardará el informe.",
                file_name=f"Nuevo Informe.txt",
                file_type=ft.FilePickerFileType.MEDIA,
                allowed_extensions=['txt']
            )
        else:
            self.open_dialog(SmAlert(
                theme=self.theme,
                title="INFORMACIÓN",
                msg="No hay imágenes seleccionadas para incluir en el informe.",
                important="Debe seleccionar al menos una imagen analizada para poder registrar un nuevo informe de análisis.",
                alert="info",
                close_dlg=self.close_dialog
            ))
    
    def fpk_save_report_resolved(self, e:ft.FilePickerResultEvent):
        if e.path is not None:
            report_id = self.controller.save_report()
            for image_report in self.current_report:
                if image_report.is_selected():
                    self.images[image_report.image_index].controller.save_report_results(report_id, e.path)
            self.notify(
                title="Guardado exitoso",
                text="El Informe se ha guardado correctamente en la base de datos y en el directorio elegido.",
                notification="success"
            )
        self.page.overlay.remove(self.fpk_dialog)
        self.page.update()
        self.saving(False)

    def b_cancel_save_report_clicked(self, e:ft.ControlEvent):
        self.saving(False)
    
    def b_show_history_clicked(self, e:ft.ControlEvent):
        self.upd_view("history")
        self.update()

    def b_confirm_report_deletion_clicked(self, e:ft.ControlEvent):
        self.close_dialog(e.control.data.data)
        if self.controller.delete_report(e.control.data.data.data):
            self.display_reports_history()
            self.notify(
                title="Eliminación completada",
                text="El Informe se ha eliminado correctamente de la base de datos.",
                notification="success"
            )
        else:
            self.open_dialog(SmAlert(
                theme=self.theme,
                close_dlg=self.close_dialog,
                title="ERROR",
                msg="No se ha podido completar la eliminación del informe porque usted no es el técnico que lo registró.",
                important="Si considera realmente necesaria su eliminación contacte con el administrador del sistema.",
                alert="error"
            ))

    def chb_select_all_activated(self, e:ft.ControlEvent):
        self.has_selected = True
        for image_report in self.current_report:
            image_report.upd_selection(selection_value="true")
    
    def chb_select_all_deactivated(self, e:ft.ControlEvent):
        self.has_selected = False
        for image_report in self.current_report:
            image_report.upd_selection(selection_value="false")

    # METODOS DE ACCION
    def saving(self, saving:bool):
        for image_report in self.current_report:
            if saving:
                image_report.upd_selection(selection_mode=True, selection_value="true")
            else:
                image_report.upd_selection(selection_mode=False, selection_value="false")
        self.chb_select_all.visible = True if saving else False
        self.chb_select_all.upd(value="true" if saving else "false")
        self.b_show_history.visible = False if saving else True
        self.b_save_report.visible = False if saving else True
        self.b_back.visible = False if saving else True
        self.b_close_dialog.visible = False if saving else True
        self.b_only_save_report.visible = True if saving else False
        self.b_save_export_report.visible = True if saving else False
        self.b_cancel_save_report.visible = True if saving else False
        self.has_selected = True if saving else False
        self.update()

    def item_selection_changed(self, changed_to:str):
        if changed_to == "false":
            self.chb_select_all.upd(value="false")
            for image_report in self.current_report:
                if image_report.is_selected():
                    self.has_selected = False
                    break
        else:
            self.has_selected = True
            all_selected = True
            for image_report in self.current_report:
                if not image_report.is_selected():
                    all_selected = False
                    break
            if all_selected:
                self.chb_select_all.upd(value="true")
    
    def display_reports_history(self):
        self.controller.load_reports()
        self.reports_history = SmReportsHistory(
            theme=self.theme,
            width=self.content_width,
            reports=self.controller.listed_reports,
            fn_display_report_details=self.display_report_details,
            fn_show_deletion_confirmation=self.show_deletion_confirmation

        )
        self.dlg_content.content.controls = [self.reports_history]
        self.update()

    def display_report_details(self, report_index):
        self.controller.load_report_details(report_index)
        self.upd_view("report_details")

    def show_deletion_confirmation(self, report_index):
        self.open_dialog(SmAlert(
            theme=self.theme,
            close_dlg=self.close_dialog,
            title="Eliminando informe",
            msg="¿Está seguro(a) de que desea eliminar este informe?",
            data=report_index,
            confirm_action=self.b_confirm_report_deletion_clicked
        ))

    def upd_view(self, new_view:str):
        if new_view == "current_report":
            self.content_view = "current_report"
            self.txt_dlg_title.value = "Resultados del análisis actual"
            self.dlg_content.content.controls = self.current_report
            self.b_save_report.visible = True
            self.b_show_history.visible = True
        elif new_view == "history":
            self.content_view = "history"
            self.txt_dlg_title.value = "Historial de informes"
            if self.reports_history is None:
                self.display_reports_history()
            else:
                self.dlg_content.content.controls = [self.reports_history]
            if self.current_report is not None:
                self.b_save_report.visible = False
                self.b_show_history.visible = False
        elif new_view == "report_details":
            self.txt_dlg_title.value = f"Detalles del informe {self.controller.detailed_report_name()}"
            self.content_view = "report_details"
            self.dlg_content.content.controls = [
                SmImageReport(
                    theme=self.theme,
                    image_name=self.controller.image_name(i),
                    image_results=self.controller.image_grains(i),
                    image_index=i,
                    image_b64=self.controller.image_b64src(i),
                    image_size=self.controller.image_size(i),
                    fn_item_selection_change=self.item_selection_changed
                ) for i in range(len(self.controller.listed_images))
            ]
        self.update()

"""Calet: a visual components library based on Flet framework
   - Buttons module"""

import flet as ft
from calet.calet_theme import ClTheme
from calet.calet_errors import ClError
import math

# - text button (ok) (ok)
class ClTextButton(ft.UserControl):
    """Represents a text button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, text:str=None, icon:str=None, hover_icon:str=None,
                 content_size:int=16, content_padding:int=5, width:int=None, height:int=None, radius:int=5,
                 expand:bool|int=False, rounded:bool=True, enabled:bool=True, data=None, action=None, hover_action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - text: is the text to be displayed in the button.
        - icon: is the icon to be displayed in the button.
        - hover_icon: is the icon to be displayed in the button when it's on hover.
        - content_size: is the size of the text and icons of the button.
        - content_padding: is the padding from the button border to the text and icon inside.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - radius: is a custom radius for the button corners.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        - hover_action: is the custom function to execute when the button is hovered.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if text is not None and not isinstance(text, str):
            raise ClError(
                error="Argument Error: <<text>> must be string"
            )
        if icon is not None and not isinstance(icon, str):
            raise ClError(
                error="Argument Error: <<icon>> must be string"
            )
        if hover_icon is not None and not isinstance(hover_icon, str):
            raise ClError(
                error="Argument Error: <<hover_icon>> must be string"
            )
        if not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer"
            )
        if not isinstance(content_padding, int):
            raise ClError(
                error="Argument Error: <<content_padding>> must be integer"
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if not isinstance(radius, int):
            raise ClError(
                error="Argument Error: <<radius>> must be integer"
            )
        if not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        if not isinstance(rounded, bool):
            raise ClError(
                error="Argument Error: <<rounded>> must be boolean"
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )

        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.text = text
        self.icon = icon
        self.hover_icon = hover_icon if hover_icon is not None else self.icon
        self.content_size = content_size
        self.content_padding = content_padding
        self.width = width
        self.height = height
        self.radius = radius
        self.expand = expand
        self.rounded = rounded
        self.enabled = enabled
        self.data = data
        self.action = action
        self.hover_action = hover_action
    
    def build(self):
        
        # BUTTON CONTENT
        # - button icon
        if self.icon is not None:
            self.button_icon = ft.Icon(
                name=self.icon,
                color=self.theme.font_one,
                size=self.content_size+4
            )
        # - button text
        if self.text is not None:
            self.button_text = ft.Text(
                value=self.text,
                color=self.theme.font_one,
                text_align=ft.TextAlign.CENTER,
                size=self.content_size
            )

        # BUTTON
        self.button = ft.TextButton(
            data=self,
            width=self.width,
            height=self.height,
            style=ft.ButtonStyle(
                bgcolor={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                },
                overlay_color={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                },
                shape=ft.RoundedRectangleBorder(radius=self.radius) if self.rounded else ft.StadiumBorder(),
                animation_duration=200,
                padding=self.content_padding
            ),
            disabled=not self.enabled,
            autofocus=False,
            content=ft.Row(
                spacing=5,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[]
            ),
            on_click=self.action,
            on_hover=self.b_hovered
        )
        # - adding the button content
        if self.icon is not None:
            self.button.content.controls.append(self.button_icon)
        if self.text is not None:
            self.button.content.controls.append(self.button_text)
        
        return self.button
    
    def b_hovered(self, e:ft.HoverEvent):
        if self.icon is not None:
            self.button_icon.name = self.hover_icon if e.data == "true" else self.icon
            self.button_icon.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        if self.text is not None:
            self.button_text.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        self.update()
        if self.hover_action is not None:
            self.hover_action(e)

    def upd(self, theme:ClTheme=None, enabled:bool=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: a flag saying the new available status of the button.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if enabled is not None and not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        if theme is not None:
            self.theme = theme
            if self.icon is not None:
                self.button_icon.color = self.theme.font_one
            if self.text is not None:
                self.button_text.color = self.theme.font_one
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
        if enabled is not None:
            self.enabled = enabled
            self.button.disabled = not enabled
        self.update()

# - button (ok) (ok)
class ClButton(ClTextButton):
    """Represents a button with normal aspect to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, text:str=None, icon:str=None, hover_icon:str=None,
                 content_size:int=16, content_padding:int=5, width:int=None, height:int=None, radius:int=5,
                 expand:bool|int=False, rounded:bool=True, primary_ascpect:bool=True, enabled:bool=True, data=None, action=None, hover_action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - text: is the text to be displayed in the button.
        - icon: is the icon to be displayed in the button.
        - hover_icon: is the icon to be displayed in the button when it's on hover.
        - content_size: is the size of the text and icons of the button.
        - content_padding: is the padding from the button border to the text and icon inside.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - radius: is a custom radius for the button corners.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - primary_aspect: is a flag saying if the button must be displayed with primary or secondary aspect.
        - enabled: is a flag saying when the button is enabled or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        - hover_action: is the custom function to execute when the button is hovered.
        """
        # VALIDATION BLOCK
        if not isinstance(primary_ascpect, bool):
            raise ClError(
                error="Argument Error: <<primary_aspect>> must be boolean"
            )

        # INITIALIZATION BLOCK
        super().__init__(
            theme = theme,
            text = text,
            icon = icon,
            hover_icon = hover_icon if hover_icon is not None else icon,
            content_size = content_size,
            content_padding = content_padding,
            width = width,
            height = height,
            radius = radius,
            expand = expand,
            rounded = rounded,
            enabled = enabled,
            data = data,
            action = action,
            hover_action = hover_action
        )
        self.primary_aspect = primary_ascpect
        
    def build(self):
        super().build()
        if self.primary_aspect:
            if self.icon is not None:
                self.button_icon.color = self.theme.font_two
            if self.text is not None:
                self.button_text.color = self.theme.font_two
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.action,
                ft.MaterialState.HOVERED: self.theme.action_hovered,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.action,
                ft.MaterialState.HOVERED: self.theme.action_hovered,
            }
        else:
            if self.icon is not None:
                self.button_icon.color = self.theme.primary
            if self.text is not None:
                self.button_text.color = self.theme.primary
            self.button.style.side = ft.BorderSide(width=1, color=self.theme.primary)
        return self.button
    
    def b_hovered(self, e: ft.HoverEvent):
        if self.primary_aspect:
            if self.icon is not None:
                self.button_icon.name = self.hover_icon if e.data == "true" else self.icon
                self.button_icon.color = self.theme.font_three if e.data == "true" else self.theme.font_two
            if self.text is not None:
                self.button_text.color = self.theme.font_three if e.data == "true" else self.theme.font_two
        self.update()

# - accept button (ok) (ok)
class ClAcceptButton(ClButton):
    """Represents a button with accept aspect to be used in Flet apps.
    """
    def build(self):
        super().build()
        self.button.style.bgcolor = {
            ft.MaterialState.DEFAULT: self.theme.accept,
            ft.MaterialState.HOVERED: self.theme.accept_hovered,
        }
        self.button.style.overlay_color = {
            ft.MaterialState.DEFAULT: self.theme.accept,
            ft.MaterialState.HOVERED: self.theme.accept_hovered,
        }
        return self.button

# cancel button (ok) (ok)
class ClCancelButton(ClButton):
    """Represents a button with cancel aspect to be used in Flet apps.
    """
    def build(self):
        super().build()
        self.button.style.bgcolor = {
            ft.MaterialState.DEFAULT: self.theme.cancel,
            ft.MaterialState.HOVERED: self.theme.cancel_hovered
        }
        self.button.style.overlay_color = {
            ft.MaterialState.DEFAULT: self.theme.cancel,
            ft.MaterialState.HOVERED: self.theme.cancel_hovered
        }
        return self.button

# select button (ok) (ok)
class ClSelectButton(ClTextButton):
    """Represents a button that alternate between selected and not selected status when is clicked 
    to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, text:str=None, icon:str=None, hover_icon:str=None, selected_icon:str=None, 
                 hover_selected_icon:str=None, content_size:int=16, content_padding:int=5, width:int=None, height:int=None,
                 radius:int=5, rounded:bool=True, expand:bool|int=False, enabled:bool=True, selected:bool=False,
                 data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - text: is the text to be displayed in the button.
        - icon: is the icon to be displayed in the button.
        - hover_icon: is the icon to be displayed in the button when it's hovered.
        - selected_icon: is the icon to be displayed in the button when it's selected.
        - hover_selected_icon: is the icon to be displayed in the button when it's hovered and selected.
        - content_size: is the size of the text and icons of the button.
        - content_padding: is the padding from the button border to the text and icon inside.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - radius: is a custom radius for the button corners.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - selected: is a flag saying when the button is selected or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        """
        # SUPER BLOCK
        super().__init__(
            theme=theme,
            text=text,
            icon=icon,
            hover_icon=hover_icon,
            content_size=content_size,
            content_padding=content_padding,
            width=width,
            height=height,
            radius=radius,
            expand=expand,
            rounded=rounded,
            enabled=enabled,
            data=data,
            action=action
        )
        # VALIDATION BLOCK
        if selected_icon is not None and not isinstance(selected_icon, str):
            raise ClError(
                error="Argument Error: <<selected_icon>> must be string"
            )
        if hover_selected_icon is not None and not isinstance(hover_selected_icon, str):
            raise ClError(
                error="Argument Error: <<hover_selected_icon>> must be string"
            )
        if not isinstance(selected, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        # INITIALIZATION BLOCK
        self.selected_icon = selected_icon if selected_icon is not None else self.hover_icon
        self.hover_selected_icon = hover_selected_icon if hover_selected_icon is not None else self.selected_icon
        self.selected = selected
    
    def build(self):

        super().build()

        # BUTTON CONTENT
        # - button selected icon
        if self.icon is not None:
            if self.selected:
                self.button_icon.name = self.selected_icon
        else:
            if self.selected_icon is not None:
                self.button_icon = ft.Icon(
                    name=self.icon if not self.selected else self.selected_icon,
                    color=self.theme.font_one,
                    size=self.content_size+4
                )
                self.button.content.controls.insert(0,self.button_icon)

        # BUTTON
        if self.selected:
            if self.icon is not None or self.selected_icon is not None:
                self.button_icon.name = self.selected_icon
                self.button_icon.color = self.theme.font_two
            if self.text is not None:
                self.button_text.color = self.theme.font_two
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_1,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_1,
            }
        self.button.on_click = self.b_clicked
        return self.button
    
    # override
    def b_hovered(self, e: ft.HoverEvent):
        if self.selected:
            if self.selected_icon is not None:
                self.button_icon.name = self.hover_selected_icon if e.data == "true" else self.selected_icon
            self.update()
        else:
            super().b_hovered(e)
    
    def b_clicked(self, e:ft.TapEvent):
        self.selected = not self.selected
        if self.icon is not None or self.selected_icon is not None:
            self.button_icon.name = self.icon if not self.selected else self.selected_icon
            self.button_icon.color = self.theme.font_one if not self.selected else self.theme.font_three
        if self.text is not None:
            self.button_text.color = self.theme.font_one if not self.selected else self.theme.font_three
        self.button.style.bgcolor = {
            ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
        }
        self.button.style.overlay_color = {
            ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
        }
        self.update()
        if self.action is not None:
            self.action(e)

    def upd(self, theme:ClTheme=None, enabled:bool=None, selected:bool=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: a flag saying the new available status of the button.
        - selected: a flag saying the new selection status of the button.
        """
        super().upd(theme, enabled)
        if selected is not None and not isinstance(selected, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if selected is not None:
            self.selected = selected
            if self.icon is not None or self.selected_icon is not None:
                self.button_icon.color = self.theme.font_one if not self.selected else self.theme.font_three
            if self.text is not None:
                self.button_text.color = self.theme.font_one if not self.selected else self.theme.font_three
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
            }
        self.update()

# mode button
class ClModeButton:
    pass

# icon button (ok) (ok)
class ClIconButton(ft.UserControl):
    """Represents an icon button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, icon:str=None, selected_icon:str=None, content_size:int=16, width:int=None,
                 height:int=None, expand:bool|int=None, rounded:bool=True, enabled:bool=True, selected:bool=False,
                 data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - icon: is the icon to be displayed in the button.
        - selected_icon: is the icon to be displayed in the button when it's selected.
        - content_size: is the size of the text and icons of the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - selected: is a flag saying when the button is selected or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if icon is not None and not isinstance(icon, str):
            raise ClError(
                error="Argument Error: <<icon>> must be string"
            )
        if selected_icon is not None and not isinstance(selected_icon, str):
            raise ClError(
                error="Argument Error: <<selected_icon>> must be string"
            )
        if not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer"
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        if not isinstance(rounded, bool):
            raise ClError(
                error="Argument Error: <<rounded>> must be boolean"
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if not isinstance(selected, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )

        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.icon = icon
        self.selected_icon = selected_icon if selected_icon is not None else self.icon
        self.content_size = content_size
        self.width = width
        self.height = height
        self.expand = expand
        self.rounded = rounded
        self.enabled = enabled
        self.selected = selected
        self.data = data
        self.action = action
    
    def build(self):
        
        # BUTTON
        self.button = ft.IconButton(
            data=self,
            width=self.width,
            height=self.height,
            icon=self.icon,
            selected_icon=self.selected_icon,
            icon_size=self.content_size+4,
            style=ft.ButtonStyle(
                color={
                    ft.MaterialState.DEFAULT: self.theme.font_one,
                    ft.MaterialState.HOVERED: self.theme.font_two,
                    ft.MaterialState.SELECTED: self.theme.font_two
                },
                bgcolor={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                    ft.MaterialState.SELECTED: self.theme.transparent_1
                },
                overlay_color={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                    ft.MaterialState.SELECTED: self.theme.transparent_1
                },
                shadow_color="black",
                animation_duration=200,
                padding=0,
                shape=ft.RoundedRectangleBorder(radius=5) if self.rounded else ft.StadiumBorder()
            ),
            disabled=not self.enabled,
            selected=self.selected,
            autofocus=False,
            on_click=self.b_clicked
        )
        
        return self.button

    def b_clicked(self, e:ft.TapEvent):
        self.selected = not self.selected
        self.button.selected = self.selected
        self.update()
        if self.action is not None:
            self.action(e)

    def upd(self, theme:ClTheme=None, enabled:bool=None, selected=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: a flag saying the new available status of the button.
        - selected: a flag saying the new selection status of the button.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if enabled is not None and not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        if selected is not None and not isinstance(selected, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if theme is not None:
            self.theme = theme
            self.button.style.color = {
                ft.MaterialState.DEFAULT: self.theme.font_one,
                ft.MaterialState.HOVERED: self.theme.font_two,
                ft.MaterialState.SELECTED: self.theme.font_two
            }
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
                ft.MaterialState.SELECTED: self.theme.transparent_1
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
                ft.MaterialState.SELECTED: self.theme.transparent_1
            }
        if enabled is not None:
            self.enabled = enabled
            self.button.disabled = not enabled
        if selected is not None:
            self.selected = selected
            self.button.selected = selected
        self.update()

# toggle button
class ClToggleButton(ClTextButton):

    def __init__(self, theme:ClTheme, content_size:int=16, content_padding:int=5, width:int=None, height:int=None,
                 radius:int=5, rounded:bool=True, expand:bool|int=False, enabled:bool=True, selected:bool=False,
                 data=None, action=None, hover_action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - selected: is a flag saying when the button is selected or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        - hover_action: is the custom function to execute when the button is hovered.
        """
        # SUPER BLOCK
        super().__init__(
            theme=theme,
            text=None,
            icon=ft.icons.EXPAND_MORE,
            hover_icon=None,
            content_size=content_size,
            content_padding=content_padding,
            width=width,
            height=height,
            radius=radius,
            expand=expand,
            rounded=rounded,
            enabled=enabled,
            data=data,
            action=action,
            hover_action=hover_action
        )
        self.selected = selected

    def build(self):

        super().build()

        # BUTTON
        self.button_icon.animate_rotation = 200
        if self.selected:
            self.button_icon.rotate = math.pi
            self.button_icon.color = self.theme.font_two
        self.button.style.bgcolor = {
            ft.MaterialState.DEFAULT: self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_1,
        }
        self.button.style.overlay_color = {
            ft.MaterialState.DEFAULT: self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_1,
        }
        self.button.on_click = self.b_clicked

        return self.button
    
    def b_clicked(self, e:ft.TapEvent):
        self.selected = not self.selected
        self.button_icon.rotate = math.pi if self.selected else 0
        self.button_icon.color = self.theme.font_three if self.selected else self.theme.font_one
        self.button.style.bgcolor = {
            ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
        }
        self.button.style.overlay_color = {
            ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
            ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
        }
        self.update()
        if self.action is not None:
            self.action(e)

    def upd(self, selected:bool=None):

        if selected is not None:
            self.selected = selected
            self.button_icon.rotate = math.pi if self.selected else 0
            self.button_icon.color = self.theme.font_three if self.selected else self.theme.font_one
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent if not self.selected else self.theme.transparent_1,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if not self.selected else self.theme.transparent_1,
            }
        self.update()

# nav button (ok) (ok)
class ClNavButton(ft.UserControl):
    """Represents a navigation button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, label:str, icon:str, selected_icon:str=None, content_size:int=16, 
                 width:int=None, height:int=None, expand:bool|int=None, rounded:bool=True, 
                 enabled:bool=True, selected:bool=False, all_as_button:bool=False, data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - label: is the text to display under the navigation button.
        - icon: is the icon to be displayed in the button.
        - selected_icon: is the icon to be displayed in the button when it's selected.
        - content_size: is the size of the text and icons of the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - selected: is a flag saying when the button is selected or not.
        - all_as_button: is a flag saying if both elements, label and icon, must be displayed together as an entire button. If is True, ```rounded``` property will be ignored.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if not isinstance(label, str):
            raise ClError(
                error="Argument Error: <<text>> must be string"
            )
        if not isinstance(icon, str):
            raise ClError(
                error="Argument Error: <<icon>> must be string"
            )
        if selected_icon is not None and not isinstance(selected_icon, str):
            raise ClError(
                error="Argument Error: <<selected_icon>> must be string"
            )
        if not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer"
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        if not isinstance(rounded, bool):
            raise ClError(
                error="Argument Error: <<rounded>> must be boolean"
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if not isinstance(selected, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if not isinstance(all_as_button, bool):
            raise ClError(
                error="Argument Error: <<all_as_button>> must be boolean"
            )
        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.icon = icon
        self.selected_icon = selected_icon if selected_icon is not None else self.icon
        self.label = label
        self.content_size = content_size
        self.width = width
        self.height = height
        self.expand = expand
        self.rounded = rounded
        self.enabled = enabled
        self.selected = selected
        self.all_as_button = all_as_button
        self.data = data
        self.action = action

    def build(self):

        # BUTTON CONTENT
        # - button icon
        self.button_icon = ft.Container(
            bgcolor=self.theme.primary_block if not self.all_as_button and self.selected else self.theme.transparent,
            alignment=ft.alignment.center,
            padding=ft.padding.only(left=10, top=2, right=10, bottom=2) if self.selected else ft.padding.only(left=5, top=2, right=5, bottom=2),
            border_radius=5 if self.rounded else 50,
            animate=ft.Animation(500, ft.AnimationCurve.ELASTIC_OUT),
            content=ft.Icon(
                name=self.icon if not self.selected else self.selected_icon,
                color=self.theme.font_one if not self.selected else self.theme.primary_tonal,
                size=self.content_size+6
            ),
        )
        # - button label
        self.button_label = ft.Container(
            width=self.width-10,
            alignment=ft.alignment.center,
            content=ft.Text(
                value=self.label,
                color=self.theme.font_one,
                weight=ft.FontWeight.NORMAL if not self.selected else ft.FontWeight.BOLD,
                size=self.content_size-5,
                text_align=ft.TextAlign.CENTER
            )
        )
        if self.selected:
            self.button_label.content.color = self.theme.primary_tonal if self.all_as_button else self.theme.font_two

        # BUTTON
        self.button = ft.Container(
            data=self,
            width=self.width,
            height=self.height,
            bgcolor=self.theme.primary_block if self.all_as_button and self.selected else self.theme.transparent,
            alignment=ft.alignment.center,
            padding=5,
            border_radius=5,
            animate=100,
            animate_scale=ft.Animation(500, ft.AnimationCurve.ELASTIC_OUT) if self.selected else ft.Animation(200, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=5,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[self.button_icon]
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[self.button_label],
                    )
                ]
            ),
            on_hover=self.b_hovered,
            on_click=self.b_clicked
        )

        return self.button
    
    def b_hovered(self, e:ft.ControlEvent):
        if not self.selected:
            if self.all_as_button:
                self.button.bgcolor = self.theme.transparent_05 if e.data == "true" else self.theme.transparent
                self.button_icon.content.color = self.theme.font_two if e.data == "true" else self.theme.font_one
                self.button_label.content.color = self.theme.font_two if e.data == "true" else self.theme.font_one
            else:
                self.button_icon.bgcolor = self.theme.transparent_05 if e.data == "true" else self.theme.transparent
                self.button_icon.content.color = self.theme.font_two if e.data == "true" else self.theme.font_one
                self.button_label.content.color = self.theme.font_two if e.data == "true" else self.theme.font_one
            self.update()

    def b_clicked(self, e: ft.TapEvent):
        self.selected = not self.selected
        if self.all_as_button:
            self.button.bgcolor = self.theme.transparent_05 if not self.selected else self.theme.primary_block
            self.button_label.content.color = self.theme.font_two if not self.selected else self.theme.primary_tonal
            self.button.scale = 1 if not self.selected else 1.1
            self.button.animate_scale = ft.Animation(500, ft.AnimationCurve.ELASTIC_OUT) if self.selected else ft.Animation(200, ft.AnimationCurve.EASE_OUT)
        else:
            self.button_icon.bgcolor = self.theme.transparent_05 if not self.selected else self.theme.primary_block
            self.button_icon.padding = ft.padding.only(left=10, top=2, right=10, bottom=2) if self.selected else ft.padding.only(left=5, top=2, right=5, bottom=2)
        self.button_icon.content.color = self.theme.font_two if not self.selected else self.theme.primary_tonal
        self.button_icon.content.name = self.icon if not self.selected else self.selected_icon
        self.button_label.content.weight = ft.FontWeight.NORMAL if not self.selected else ft.FontWeight.BOLD
        self.update()
        if self.action is not None:
            self.action(e)
    
    def upd(self, theme: ClTheme = None, enabled: bool = None, selected=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: a flag saying the new available status of the button.
        - selected: a flag saying the new selection status of the button.
        """
        if theme is not None:
            self.theme = theme
            self.button_icon.content.color = self.theme.primary_tonal if self.selected else self.theme.font_one
            if self.all_as_button:
                self.button.bgcolor = self.theme.primary_block if self.selected else self.theme.transparent
                self.button_label.content.color = self.theme.primary_tonal if self.selected else self.theme.font_two
            else:
                self.button_icon.bgcolor = self.theme.primary_block if self.selected else self.theme.transparent
                self.button_label.content.color = self.theme.font_two if self.selected else self.theme.font_one
        if enabled is not None:
            self.enabled = enabled
            if self.all_as_button:
                self.button.disabled = not enabled
            else:
                self.button_icon.disabled = not enabled
        if selected is not None:
            self.selected = selected
            self.button_icon.content.color = self.theme.primary_tonal if self.selected else self.theme.font_one
            self.button_icon.content.name = self.selected_icon if self.selected else self.icon
            self.button_label.content.weight = ft.FontWeight.NORMAL if not self.selected else ft.FontWeight.BOLD
            if self.all_as_button:
                self.button.scale = 1.1 if self.selected else 1
                self.button.animate_scale = ft.Animation(500, ft.AnimationCurve.ELASTIC_OUT) if self.selected else ft.Animation(200, ft.AnimationCurve.EASE_OUT)
                self.button.bgcolor = self.theme.primary_block if self.selected else self.theme.transparent
                self.button_label.content.color = self.theme.primary_tonal if self.selected else self.theme.font_two
            else:
                self.button_icon.padding = ft.padding.only(left=10, top=2, right=10, bottom=2) if self.selected else ft.padding.only(left=5, top=2, right=5, bottom=2)
                self.button_icon.bgcolor = self.theme.primary_block if self.selected else self.theme.transparent
                self.button_label.content.color = self.theme.font_two if self.selected else self.theme.font_one
        self.update()

# window button (ok) (ok)
class ClWinButton(ft.UserControl):
    """Represents a window action button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, winaction="close", content_size:int=16, width:int=None, height:int=None,
                 expand:bool|int=None, data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - winaction: is the type of window action of the button. Can be 'close', 'minimize', 'maximize' or 'unmaximize'.
        - content_size: is the size of the text and icons of the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked. If it's None, the executed action will depends on the ```winaction``` by default.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if winaction not in("close", "minimize", "maximize","unmaximize"):
            raise ClError(
                error="Argument Error: <<winaction>> must be 'close', 'minimize', 'maximize' or 'unmaximize'"
            )
        if not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer"
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.winaction = winaction
        self.icon = {
            "close": ft.icons.CLOSE,
            "minimize": ft.icons.MINIMIZE,
            "maximize": ft.icons.SQUARE_OUTLINED,
            "unmaximize": ft.icons.SQUARE
        }[winaction]
        self.content_size = content_size
        self.expand = expand
        self.data = data
        self.action = action

    def build(self):

        # BUTTON
        self.button = ft.IconButton(
            data=self,
            width=self.width,
            height=self.height,
            icon=self.icon,
            icon_size=self.content_size,
            style=ft.ButtonStyle(
                color={
                    ft.MaterialState.DEFAULT: self.theme.font_one,
                    ft.MaterialState.HOVERED: self.theme.font_two
                },
                bgcolor={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05 if self.winaction != "close" else self.theme.cancel,
                },
                overlay_color={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05 if self.winaction != "close" else self.theme.cancel,
                },
                shadow_color="black",
                animation_duration=200,
                padding=5,
                shape=ft.RoundedRectangleBorder(radius=5)
            ),
            autofocus=False,
            on_click=self.b_clicked
        )
        
        return self.button

    def b_clicked(self, e:ft.TapEvent):

        if self.action is not None:
            self.action()
        else:
            if self.winaction == "close":
                self.page.window_destroy()
            elif self.winaction == "minimize":
                self.page.window_minimized = True
                self.page.update()
            elif self.winaction == "maximize":
                self.page.window_maximized = True
                self.button.icon = ft.icons.SQUARE
                self.winaction = "unmaximize"
                self.update()
                self.page.update()
            elif self.winaction == "unmaximize":
                self.page.window_maximized = False
                self.button.icon = ft.icons.SQUARE_OUTLINED
                self.winaction = "maximize"
                self.update()
                self.page.update()

    def upd(self, theme:ClTheme=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if theme is not None:
            self.theme = theme
            self.button.style.color = {
                ft.MaterialState.DEFAULT: self.theme.font_one,
                ft.MaterialState.HOVERED: self.theme.font_two
            }
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if self.winaction != "close" else self.theme.cancel,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05 if self.winaction != "close" else self.theme.cancel,
            }
        self.update()

# color button (ok) (ok)
class ClColorButton(ClIconButton):
    """Represents a color selection button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, color:str="blue", content_size:int=30, width:int=None, height:int=None, 
                 expand:bool|int=None, rounded:bool=True, enabled:bool=True, selected:bool=False, data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - color: is the color to be displayed in the button.
        - content_size: is the size of the text and icon in the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - rounded: is a flag saying when the button shape is rectangular with rounded corners or circular.
        - enabled: is a flag saying when the button is enabled or not.
        - selected: is a flag saying when the button is selected or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        """
        # SUPER BLOCK
        super().__init__(
            theme=theme,
            icon=ft.icons.SQUARE_ROUNDED,
            content_size=content_size,
            width=width,
            height=height,
            expand=expand,
            rounded=rounded,
            enabled=enabled,
            selected=selected,
            data=data,
            action=action
        )
        # VALIDATION BLOCK
        if not isinstance(color, str):
            raise ClError(
                error="Argument Error: <<color>> must be string"
            )
        self.color = color
    
    def build(self):
        
        super().build()
        self.button.icon_color = self.color
        self.button.selected_icon_color = self.color
        return self.button

# menu option button (ok) (ok)
class ClOptionButton(ft.UserControl):
    """Represents a menu option button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, sub_options:list=None, text:str=None, icon:str=None, 
                 hover_icon:str=None, content_size:int=16, width:int=None, height:int=None, expand:bool|int=None, 
                 enabled:bool=True, data=None, action=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - sub_options: is a list of ```calet_button.ClOptionButton``` objects to display in a submenu.
        - text: is the text to be displayed in the button.
        - icon: is the icon to be displayed in the button.
        - hover_icon: is the icon to be displayed in the button when it's on hover.
        - content_size: is the size of the text and icons of the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more information.
        - enabled: is a flag saying when the button is enabled or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - action: is the custom function to execute when the button is clicked.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if text is not None and not isinstance(text, str):
            raise ClError(
                error="Argument Error: <<text>> must be string"
            )
        if icon is not None and not isinstance(icon, str):
            raise ClError(
                error="Argument Error: <<icon>> must be string"
            )
        if hover_icon is not None and not isinstance(hover_icon, str):
            raise ClError(
                error="Argument Error: <<hover_icon>> must be string"
            )
        if content_size is not None and not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer"
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean"
            )
        if sub_options is not None:
            if not isinstance(sub_options, list):
                raise ClError(
                    error="Argument Error: <<sub_options>> must be a list of 'calet_button.ClOptionButton' objects"
                )
            else:
                for i in range(len(sub_options)):
                    if not isinstance(sub_options[i], ClOptionButton):
                        raise ClError(
                            error=f"Argument Error: <<sub_options[{i}]>> must be a 'calet_button.ClOptionButton' object"
                        )
        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.sub_options = sub_options
        self.text = text
        self.icon = icon
        self.hover_icon = hover_icon if hover_icon is not None else icon
        self.content_size = content_size
        self.width = width
        self.height = height
        self.enabled = enabled
        self.data = data
        self.action = action
    
    def build(self):

        # BUTTON CONTENT
        # - button icon
        if self.icon is not None:
            self.button_icon = ft.Icon(
                name=self.icon,
                color=self.theme.font_one,
                size=self.content_size+4
            )
        # - button text
        if self.text is not None:
            self.button_text = ft.Text(
                value=self.text,
                color=self.theme.font_one,
                text_align=ft.TextAlign.CENTER,
                size=self.content_size
            )

        # BUTTON
        # - without sub options
        if not self.sub_options:
            self.button = ft.MenuItemButton(
                data=self.data,
                width=self.width,
                height=self.height,
                style=ft.ButtonStyle(
                    bgcolor={
                        ft.MaterialState.DEFAULT: self.theme.transparent,
                        ft.MaterialState.HOVERED: self.theme.transparent_05,
                    },
                    overlay_color={
                        ft.MaterialState.DEFAULT: self.theme.transparent,
                        ft.MaterialState.HOVERED: self.theme.transparent_05,
                    },
                    shape=ft.RoundedRectangleBorder(radius=5),
                    padding=5,
                    animation_duration=200
                ),
                disabled=not self.enabled,
                focus_on_hover=False,
                on_hover=self.b_hovered,
                on_click=self.action
            )
        # - with sub options
        else:
            self.button = ft.SubmenuButton(
                data=self,
                width=self.width,
                height=self.height,
                style=ft.ButtonStyle(
                    bgcolor={
                        ft.MaterialState.DEFAULT: self.theme.transparent,
                        ft.MaterialState.HOVERED: self.theme.transparent_05,
                    },
                    overlay_color={
                        ft.MaterialState.DEFAULT: self.theme.transparent,
                        ft.MaterialState.HOVERED: self.theme.transparent_05,
                    },
                    shape=ft.RoundedRectangleBorder(radius=5),
                    padding=5,
                    animation_duration=200
                ),
                menu_style=ft.MenuStyle(
                    bgcolor=self.theme.background_two,
                    surface_tint_color=self.theme.transparent,
                    shadow_color="black",
                    padding=5,
                    elevation=5,
                    shape=ft.RoundedRectangleBorder(radius=5),
                    side=ft.BorderSide(
                        width=1,
                        color=self.theme.divider
                    )
                ),
                disabled=not self.enabled,
                controls=[
                    ft.MenuItemButton(width=0,height=5)
                ]+self.sub_options+[
                    ft.MenuItemButton(width=0,height=5)
                ],
                on_hover=self.b_hovered
            )
        if self.icon is not None and self.text is not None:
            self.button.leading = self.button_icon
            self.button.content = self.button_text
        elif self.icon is not None or self.text is not None:
            self.button.content = self.button_text if self.text is not None else self.button_icon

        return self.button

    # METODOS MANEJADORES DE EVENTOS
    def b_hovered(self, e:ft.HoverEvent):
        if self.icon is not None:
            self.button_icon.name = self.hover_icon if e.data == "true" else self.icon
            self.button_icon.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        if self.text is not None:
            self.button_text.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        self.update()
    
    def upd(self,  theme:ClTheme=None, enabled:bool=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: is a flag saying the new enable status of the button.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if enabled is not None and not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        if theme is not None:
            self.theme = theme
            if self.icon is not None:
                self.button_icon.color = self.theme.font_one
            if self.text is not None:
                self.button_text.color = self.theme.font_one
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
            if isinstance(self.button, ft.SubmenuButton):
                self.button.menu_style.bgcolor = self.theme.background_one
                self.button.menu_style.side.color = self.theme.font_one
        if enabled is not None:
            self.enabled = enabled
            self.button.disabled = not enabled
        self.update()

# menu button (ok) (ok)
class ClMenuButton(ft.UserControl):
    """Represents a menu button that display a context menu when is clicked
    to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, options:list[ClOptionButton], main_button:ClTextButton=None, main_to_left:bool=True, 
                 text:str=None, icon:str=None, hover_icon:str=None, icon_to_left:bool=True, content_size:int=16,
                 width:int=None, height:int=None, expand:bool|int=None, rounded:bool=True, enabled:bool=True, data=None):
        """Use this properties to personalize the button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the button.
        - options: is a list of ```calet_button.ClOptionButton``` buttons to display in the opened menu.
        - main_button: is a text button to display on the side of the menu button.
        - main_to_left: is a flag saying if the main button must be displayed in the left or right side.
        - text: is the text to be displayed in the button.
        - icon: is the icon to be displayed in the button.
        - hover_icon: is the icon to be displayed in the button when it's on hover.
        - icon_to_left: is a flag saying if the main icon of the menu button must be displayed in the left or right side. If no text was given this property will be ignored.
        - content_size: is the size of the text and icons of the button.
        - width: is a custom width for the button.
        - height: is a custom height for the button.
        - expand: is the responsive expansion of the button in his container. See ```expand``` Flet property for more  information.
        - rounded: is a flag saying when the button shape is rectangular (True) or circular (False).
        - enabled: is a flag saying when the button is enabled or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class."
            )
        if main_button is not None and not isinstance(main_button, ClTextButton):
            raise ClError(
                error="Argument Error: <<main_button>> must be an instance of 'calet_button.ClTextButton' class."
            )
        if not isinstance(main_to_left, bool):
            raise ClError(
                error="Argument Error: <<main_to_left>> must be boolean."
            )
        if text is not None and not isinstance(text, str):
            raise ClError(
                error="Argument Error: <<text>> must be string"
            )
        if icon is not None and not isinstance(icon, str):
            raise ClError(
                error="Argument Error: <<icon>> must be string"
            )
        if hover_icon is not None and not isinstance(hover_icon, str):
            raise ClError(
                error="Argument Error: <<hover_icon>> must be string"
            )
        if not isinstance(icon_to_left, bool):
            raise ClError(
                error="Argument Error: <<icon_to_left>> must be boolean."
            )
        if not isinstance(content_size, int):
            raise ClError(
                error="Argument Error: <<content_size>> must be integer."
            )
        if width is not None and not isinstance(width, int):
            raise ClError(
                error="Argument Error: <<width>> must be integer"
            )
        if height is not None and not isinstance(height, int):
            raise ClError(
                error="Argument Error: <<height>> must be integer"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean."
            )
        if not isinstance(rounded, bool):
            raise ClError(
                error="Argument Error: <<rounded>> must be boolean."
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<selected>> must be boolean."
            )
        if not isinstance(options, list):
            raise ClError(
                error="Argument Error: <<options>> must be a list of 'calet_button.ClOptionButton' objects."
            )
        else:
            for i in range(len(options)):
                if not isinstance(options[i], ClOptionButton):
                    raise ClError(
                        error=f"Argument Error: <<options[{i}]>> must be a 'calet_button.ClOptionButton' object."
                    )
        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        self.options = options
        self.main_button = main_button
        self.main_to_left = main_to_left
        self.text = text
        self.icon = icon
        self.hover_icon = hover_icon if hover_icon is not None else icon
        self.icon_to_left = icon_to_left
        self.content_size = content_size
        self.expand = expand
        self.rounded = rounded
        self.enabled = enabled
        self.data = data
    
    def build(self):

        # MENU BUTTON CONTENT
        # - expand menu icon
        if self.icon is None and self.text is None:
            self.menu_icon = ft.Icon(
                name=ft.icons.EXPAND_MORE,
                color=self.theme.font_one,
                size=self.content_size+4
            )
        # - menu button icon
        if self.icon is not None:
            self.button_icon = ft.Icon(
                name=self.icon,
                color=self.theme.font_one,
                size=self.content_size+4
            )
        # - menu button text
        if self.text is not None:
            self.button_text = ft.Text(
                value=self.text,
                color=self.theme.font_one,
                size=self.content_size,
                text_align=ft.TextAlign.CENTER
            )
        
        # MENU BUTTON
        self.button = ft.SubmenuButton(
            data=self,
            width=self.width,
            height=self.height,
            style=ft.ButtonStyle(
                bgcolor={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                },
                overlay_color={
                    ft.MaterialState.DEFAULT: self.theme.transparent,
                    ft.MaterialState.HOVERED: self.theme.transparent_05,
                },
                shape=ft.RoundedRectangleBorder(radius=5) if self.rounded else ft.StadiumBorder(),
                padding=5,
                animation_duration=200
            ),
            menu_style=ft.MenuStyle(
                bgcolor=self.theme.background_two,
                surface_tint_color=self.theme.transparent,
                shadow_color="black",
                padding=5,
                elevation=5,
                shape=ft.RoundedRectangleBorder(radius=5),
                side=ft.BorderSide(
                    width=1,
                    color=self.theme.divider
                ),
            ),
            disabled=not self.enabled,
            controls=self.options,
            on_hover=self.b_hovered
        )
        if self.text is None:
            self.button.content = self.menu_icon if self.icon is None else self.button_icon
            self.button.width = self.content_size*2
        else:
            self.button.content = self.button_text
            if self.icon is not None and self.icon_to_left:
                self.button.leading = self.button_icon
            elif self.icon is not None:
                self.button.trailing = self.button_icon

        c_button = ft.Container(
            width=self.width,
            height=self.height,
            alignment=ft.alignment.center,
            border_radius=5 if self.rounded else 50,
            content=ft.MenuBar(
                style=ft.MenuStyle(
                    alignment=ft.alignment.center,
                    bgcolor=self.theme.transparent,
                    padding=0,
                    elevation=0,
                    shape=ft.RoundedRectangleBorder(radius=5) if self.rounded else ft.StadiumBorder()
                ),
                controls=[self.button]
            )
        ) 
        return c_button if self.main_button is None else ft.Row(
            spacing=0,
            controls=[self.main_button, c_button] if self.main_to_left else [c_button, self.main_button]
        )
    
    def b_hovered(self, e:ft.HoverEvent):
        if self.icon is None and self.text is None:
            self.menu_icon.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        else:
            if self.icon is not None:
                self.button_icon.color = self.theme.font_two if e.data == "true" else self.theme.font_one
            if self.text is not None:
                self.button_text.color = self.theme.font_two if e.data == "true" else self.theme.font_one
        self.update()

    def upd(self,  theme:ClTheme=None, enabled:bool=None):
        """Update the value of all given properties.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the button.
        - enabled: is a flag saying the new enable status of the button.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if enabled is not None and not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        if theme is not None:
            self.theme = theme
            if self.icon is None and self.text is None:
                self.menu_icon.color = self.theme.font_one
            if self.main_button is not None:
                self.main_button.upd(theme=theme)
            self.button.style.bgcolor = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
            self.button.style.overlay_color = {
                ft.MaterialState.DEFAULT: self.theme.transparent,
                ft.MaterialState.HOVERED: self.theme.transparent_05,
            }
            self.button.menu_style.bgcolor = self.theme.background_one
            self.button.menu_style.side.color = self.theme.font_one
        if enabled is not None:
            self.enabled = enabled
            self.button.disabled = not enabled
            if self.main_button is not None:
                self.main_button.upd(enabled=enabled)
        self.update()

# check button (ok) (ok)
class ClCheck(ft.UserControl):
    """Represents a check button to be used in Flet apps.
    """
    def __init__(self, theme:ClTheme, value:bool=False, label:str=None, left_label:bool=True,
                 expand:bool=None, three_states:bool=False, enabled:bool=True, data=None,
                 activated_action=None, deactivated_action=None, limbo_action=None):
        """Use this properties to personalize the check button:\n
        ---
        - theme: is an instance of ```calet_theme.ClTheme``` with the colors set to paint the check.
        - label: is the text to display near the check.
        - left_label: is a flag saying if the label must appear on the left (True) or right (False) side of the check.
        - expand: is the responsive expansion of the check in his container. See ```expand``` Flet property for more information.
        - three_states: is a flag saying if the check can have three different values (True) or only two (False).
        - enabled: is a flag saying when the check is enabled or not.
        - data: is a custom and invisible data to be stored in this object for custom uses.
        - activated_action: is the custom function to execute when the check is activated.
        - deactivated_action: is the custom function to execute when the check is deactivated.
        - limbo_action: is the custom function to execute when the check isn't activated or deactivated in three states mode.
        """
        # VALIDATION BLOCK
        if not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if value is not None and not isinstance(value, bool):
            raise ClError(
                error="Argument Error: <<value>> must be boolean"
            )
        if label is not None and not isinstance(label, str):
            raise ClError(
                error="Argument Error: <<label>> must be string"
            )
        if not isinstance(left_label, bool):
            raise ClError(
                error="Argument Error: <<left_label>> must be boolean"
            )
        if expand is not None and not isinstance(expand, (bool,int)):
            raise ClError(
                error="Argument Error: <<expand>> must be integer or boolean"
            )
        if not isinstance(three_states, bool):
            raise ClError(
                error="Argument Error: <<three_states>> must be boolean"
            )
        if not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        # INITIALIZATION BLOCK
        super().__init__()
        self.theme = theme
        if not three_states:
            self.value = value if value is not None else False
        else:
            self.value = value
        self.label = label
        self.left_label = left_label
        self.expand = expand
        self.three_states = three_states
        self.enabled = enabled
        self.data = data
        self.activated_action = activated_action
        self.deactivated_action = deactivated_action
        self.limbo_action = limbo_action
    
    def build(self):

        # LABEL
        if self.label is not None:
            self.check_label = ft.Text(
                value=self.label,
                color=self.theme.font_one,
                text_align=ft.TextAlign.RIGHT if self.left_label else ft.TextAlign.LEFT
            )

        # CHECK
        self.check = ft.Checkbox(
            data=self,
            active_color=self.theme.primary,
            check_color=self.theme.font_three,
            tristate=self.three_states,
            disabled=not self.enabled,
            value=self.value,
            on_change=self.b_changed
        )

        if self.label is None:
            return self.check
        else:
            return ft.Row(
                spacing=10,
                controls=[
                    self.check_label,
                    self.check
                ] if self.left_label else [
                    self.check,
                    self.check_label
                ]
            )
    
    def b_changed(self, e:ft.ControlEvent):
        self.value = self.check.value
        if self.value and self.activated_action is not None:
            self.activated_action(e)
        elif not self.value and self.deactivated_action is not None:
            self.deactivated_action(e)
        elif self.limbo_action is not None:
            self.limbo_action(e)
        self.update()
    
    def upd(self, theme:ClTheme=None, enabled:bool=None, value:str=None):
        """Update the value of all given properties of the check.\n
        ---
        - theme: an instance of ```calet_theme.ClTheme``` containing the new colors set for the check.
        - enabled: a flag saying the new available status of the check.
        - value: a string key for the new selection value of the check. Can be 'true' for selected, 'false' for unselected or 'none' for limbo.
        """
        if theme is not None and not isinstance(theme, ClTheme):
            raise ClError(
                error="Argument Error: <<theme>> must be an instance of 'calet_theme.ClTheme' Calet class"
            )
        if enabled is not None and not isinstance(enabled, bool):
            raise ClError(
                error="Argument Error: <<enabled>> must be boolean"
            )
        if value is not None and not isinstance(value, str):
            raise ClError(
                error="Argument Error: <<value>> must be string"
            )
        elif value not in ("true","false","none"):
            raise ClError(
                error="Argument Error: <<value>> must be 'true', 'false' or 'none'"
            )
        elif value == "none" and not self.three_states:
            raise ClError(
                error="Argument Error: <<value>> can not be 'none' because this check button doesn't support three states"
            )
        if theme is not None:
            self.theme = theme
            self.check.active_color = self.theme.primary
            self.check.check_color = self.theme.font_three
            if self.label is not None:
                self.check_label.color = self.theme.font_one
        if enabled is not None:
            self.enabled = enabled
            self.check.disabled = not enabled
        if value is not None:
            self.value = {"true": True, "false": False, "none": None}[value]
            self.check.value = self.value
        self.update()

# radio button
class ClRadio:
    pass

# switch button
class ClSwitch:
    pass
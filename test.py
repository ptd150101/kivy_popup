from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.graphics import Color, Rectangle


class BlockingModalView(ModalView):
    """ModalView chặn hoàn toàn mọi tương tác bên ngoài"""

    def __init__(self, **kwargs):
        # Phải set auto_dismiss trước khi gọi super().__init__
        if 'auto_dismiss' not in kwargs:
            kwargs['auto_dismiss'] = False

        super().__init__(**kwargs)

        # Tạo lớp phủ để chặn tương tác
        self.overlay_color = (0, 0, 0, 0.7)
        self.background_color = (0, 0, 0, 0)  # Trong suốt để tự vẽ

    def on_touch_down(self, touch):
        """Chặn tất cả touch down event ngoài popup"""
        # Nếu touch nằm trong vùng content của popup
        if self.content and self.content.collide_point(*touch.pos):
            return super(ModalView, self).on_touch_down(touch)

        # Nếu touch nằm trong vùng modal (bao gồm cả border)
        if self.collide_point(*touch.pos):
            # Kiểm tra xem có phải click vào title bar không
            return super(ModalView, self).on_touch_down(touch)

        # Chặn hoàn toàn touch bên ngoài - không cho lan truyền
        return True

    def on_touch_move(self, touch):
        """Chặn tất cả touch move event ngoài popup"""
        if self.collide_point(*touch.pos):
            return super(ModalView, self).on_touch_move(touch)
        return True

    def on_touch_up(self, touch):
        """Chặn tất cả touch up event ngoài popup"""
        if self.collide_point(*touch.pos):
            return super(ModalView, self).on_touch_up(touch)
        return True

    def on_motion(self, etype, motionevent):
        """Chặn motion events (hover) ngoài popup"""
        if self.collide_point(*motionevent.pos):
            return super(ModalView, self).on_motion(etype, motionevent)
        # Trả về True để chặn sự kiện
        return True


class HoverButton(Button):
    """Button có hiệu ứng hover để test"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0.2, 0.6, 0.8, 1)
        self.is_hovered = False

    def on_enter(self):
        """Khi hover vào button"""
        if not self.is_hovered:
            self.is_hovered = True
            self.background_color = (0.3, 0.7, 0.9, 1)
            print(f"Hover vào: {self.text}")

    def on_leave(self):
        """Khi hover ra khỏi button"""
        if self.is_hovered:
            self.is_hovered = False
            self.background_color = (0.2, 0.6, 0.8, 1)
            print(f"Hover ra: {self.text}")

    def on_mouse_pos(self, window, pos):
        """Xử lý hover"""
        if self.collide_point(*self.to_widget(*pos)):
            if not self.is_hovered:
                self.on_enter()
        else:
            if self.is_hovered:
                self.on_leave()


class TestApp(App):
    def build(self):
        # Layout chính
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        # Label hướng dẫn
        info = Label(
            text='Click các button bên dưới để test.\nKhi popup mở, hover và click bên ngoài sẽ bị chặn!',
            size_hint_y=0.2
        )

        # Các button để test interaction
        btn1 = HoverButton(text='Button 1 (Hover test)', size_hint_y=0.2)
        btn1.bind(on_press=lambda x: print("Clicked Button 1"))

        btn2 = HoverButton(text='Button 2 (Hover test)', size_hint_y=0.2)
        btn2.bind(on_press=lambda x: print("Clicked Button 2"))

        btn3 = HoverButton(text='Button 3 (Hover test)', size_hint_y=0.2)
        btn3.bind(on_press=lambda x: print("Clicked Button 3"))

        # Button mở popup
        open_popup_btn = Button(
            text='MỞ POPUP (Test chặn tương tác)',
            size_hint_y=0.3,
            background_color=(0.8, 0.3, 0.3, 1)
        )
        open_popup_btn.bind(on_press=self.show_blocking_popup)

        # Thêm tất cả vào layout
        main_layout.add_widget(info)
        main_layout.add_widget(btn1)
        main_layout.add_widget(btn2)
        main_layout.add_widget(btn3)
        main_layout.add_widget(open_popup_btn)

        # Bind mouse position để xử lý hover
        from kivy.core.window import Window
        Window.bind(mouse_pos=btn1.on_mouse_pos)
        Window.bind(mouse_pos=btn2.on_mouse_pos)
        Window.bind(mouse_pos=btn3.on_mouse_pos)

        return main_layout

    def show_blocking_popup(self, instance):
        """Hiển thị popup chặn tất cả tương tác"""
        # Tạo content cho popup
        content = BoxLayout(orientation='vertical', padding=20, spacing=10)

        title_label = Label(
            text='POPUP ĐÃ MỞ!\n\nThử hover/click các button bên ngoài\nChúng sẽ KHÔNG phản hồi!',
            size_hint_y=0.6
        )

        popup_btn = Button(
            text='Button trong Popup (Vẫn hoạt động)',
            size_hint_y=0.2,
            background_color=(0.2, 0.8, 0.2, 1)
        )
        popup_btn.bind(on_press=lambda x: print("Clicked button TRONG popup"))

        close_btn = Button(
            text='ĐÓNG POPUP',
            size_hint_y=0.2,
            background_color=(0.8, 0.2, 0.2, 1)
        )

        content.add_widget(title_label)
        content.add_widget(popup_btn)
        content.add_widget(close_btn)

        # Tạo popup
        popup = BlockingModalView(
            size_hint=(0.8, 0.6),
            auto_dismiss=False
        )
        popup.add_widget(content)

        # Bind close button
        close_btn.bind(on_press=popup.dismiss)

        # Mở popup
        popup.open()
        print("\n=== POPUP ĐÃ MỞ - Thử tương tác với các button bên ngoài ===\n")


if __name__ == '__main__':
    TestApp().run()
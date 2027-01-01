//! nightwire los nodos de abajo del bus (temas y terminal) y la tarjeta con los tres temas propios

use std::time::Duration;

use gpui::{
    Animation, AnimationExt, AnyElement, ClickEvent, Context, FontWeight, InteractiveElement, IntoElement, MouseButton, ParentElement, Stateful, StatefulInteractiveElement, Styled, Window, Div, div,
    ease_out_quint, prelude::FluentBuilder, px, rgb,
};

use super::hover::{HoverContent, HoverOptions};
use super::layout::Position;
use super::themes::SettingTarget;
use super::{ACTIVITY_ITEM_GROUP, Workbench};

const THEMES_NODE: &str = "nightwire.themes";
const TERMINAL_NODE: &str = "nightwire.terminal";
/// id nombre nota fondo y violeta de cada tema
const THEMES: [(&str, &str, &str, u32, u32); 3] = [
    ("Nightwire Traza", "Traza", "The icon's black", 0x000000, 0x9d7cff),
    ("Nightwire Traza Noche", "Traza Noche", "Deep violet", 0x0b0718, 0xad91ff),
    ("Nightwire Traza Clara", "Traza Clara", "White and violet", 0xffffff, 0x6c43e0),
];
const CARD_WIDTH: f32 = 232.;

impl Workbench {
    /// van encima del boton de ajustes y comparten su recorrido con las flechas
    pub(super) fn nightwire_bus_nodes(&self, hover: HoverOptions, window: &Window, cx: &mut Context<Self>) -> Vec<Stateful<Div>> {
        if !self.nightwire_chrome() {
            return Vec::new();
        }
        let nodes = [(THEMES_NODE, "nightwire-swatch", "Themes", self.nightwire_themes_open), (TERMINAL_NODE, "terminal", "Toggle Terminal", self.terminal_view_visible())];
        nodes
            .into_iter()
            .map(|(key, icon, title, active)| {
                let view = match active {
                    true => self.active_view_icon(icon),
                    false => self.inactive_view_icon(icon, self.activity_item_foreground("global-activity", key, window, cx)),
                };
                let item = view
                    .id(key)
                    .group(ACTIVITY_ITEM_GROUP)
                    .role(gpui::Role::Button)
                    .aria_label(title)
                    .cursor_pointer()
                    .child(self.hover_target(key, HoverContent::Text(title.to_owned()), hover))
                    .on_click(cx.listener(move |workbench, event: &ClickEvent, window, cx| workbench.nightwire_bus_click(key, event.is_keyboard(), window, cx)));
                self.action_bar_item("global-activity", key, item, cx)
            })
            .collect()
    }

    fn nightwire_bus_click(&mut self, key: &str, keyboard: bool, window: &mut Window, cx: &mut Context<Self>) {
        match key {
            TERMINAL_NODE => drop(self.execute_command("workbench.action.terminal.toggleTerminal", Vec::new(), window, cx)),
            // con el teclado se abre el selector de siempre que ya se recorre con flechas
            _ if keyboard => drop(self.execute_command("workbench.action.selectTheme", Vec::new(), window, cx)),
            _ => self.nightwire_themes_open = !self.nightwire_themes_open,
        }
        cx.notify();
    }

    pub(super) fn nightwire_themes_card(&self, cx: &mut Context<Self>) -> Option<AnyElement> {
        if !self.nightwire_themes_open {
            return None;
        }
        let wire = self.color("focusBorder");
        let line = self.editor_part_border();
        let raised = self.color("list.activeSelectionBackground");
        let muted = self.color("descriptionForeground");
        let rows = THEMES.map(|(id, name, note, ground, accent)| {
            let current = self.theme.settings_id == id;
            let swatch = div()
                .size(px(36.))
                .flex_none()
                .rounded(px(8.))
                .border_1()
                .border_color(line)
                .bg(rgb(ground))
                .flex()
                .items_center()
                .justify_center()
                .child(div().w(px(20.)).h(px(4.)).rounded_full().bg(rgb(accent)));
            let text = div()
                .flex()
                .flex_col()
                .child(div().font_weight(FontWeight::SEMIBOLD).child(name))
                .child(div().text_size(px(11.)).text_color(muted).child(note));
            div()
                .id(id)
                .flex()
                .items_center()
                .gap(px(10.))
                .p(px(10.))
                .rounded(px(12.))
                .border_1()
                .border_color(if current { wire } else { line })
                .when(current, |row| row.bg(raised))
                .cursor_pointer()
                .hover(move |row| row.border_color(wire))
                .child(swatch)
                .child(text)
                .on_click(cx.listener(move |workbench, _: &ClickEvent, _, cx| {
                    workbench.set_color_theme(id, SettingTarget::Auto, cx);
                    cx.notify();
                }))
        });
        // el fondo invisible cierra la tarjeta al pulsar fuera
        let backdrop = div().absolute().top_0().left_0().size_full().occlude().on_mouse_down(
            MouseButton::Left,
            cx.listener(|workbench, _, _, cx| {
                cx.stop_propagation();
                workbench.nightwire_themes_open = false;
                cx.notify();
            }),
        );
        let card = div()
            .absolute()
            .bottom(px(36.))
            .map(|card| match self.arrangement().side_bar {
                Position::Right => card.right(px(54.)),
                _ => card.left(px(54.)),
            })
            .w(px(CARD_WIDTH))
            .flex()
            .flex_col()
            .gap(px(8.))
            .p(px(8.))
            .rounded(px(16.))
            .border_1()
            .border_color(wire)
            .bg(self.color("quickInput.background"))
            .text_color(self.color("foreground"))
            .shadow_lg()
            .occlude()
            .children(rows);
        let card = match self.is_motion_reduced() {
            true => card.into_any_element(),
            false => card
                .with_animation("nightwire-themes", Animation::new(Duration::from_millis(240)).with_easing(ease_out_quint()), |card, delta| card.opacity(delta).mb(px((delta - 1.) * 8.)))
                .into_any_element(),
        };
        let layer = div().absolute().top_0().left_0().size_full().child(backdrop).child(card);
        Some(super::webview_panels::over_webviews(layer))
    }
}

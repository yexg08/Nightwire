//! nightwire el marco del editor la barra inferior el buscador y el nodo de la linea actual

use gpui::{Div, ParentElement, Pixels, Rgba, Styled, div, prelude::FluentBuilder, px};

use super::Workbench;

/// radio de las cajas de texto y los botones
const CONTROL_RADIUS: f32 = 8.;
/// radio de las esquinas de abajo del marco del editor
const FRAME_RADIUS: f32 = 12.;
const NODE_SIZE: f32 = 8.;
const DOT_SIZE: f32 = 6.;

impl Workbench {
    /// el alto contraste y la densidad compacta conservan la forma original
    pub(super) fn nightwire_chrome(&self) -> bool {
        !self.theme.kind.is_high_contrast() && !self.compact_density()
    }

    pub(super) fn nightwire_radius(&self, original: f32) -> Pixels {
        px(if self.nightwire_chrome() { CONTROL_RADIUS } else { original })
    }

    /// el borde de la tarjeta desaparece cuando el marco va por debajo de las pestanas
    pub(super) fn nightwire_card_border(&self) -> Rgba {
        match self.nightwire_tabs() && self.editors.active().is_some() {
            true => gpui::transparent_black().into(),
            false => self.editor_part_border(),
        }
    }

    /// lados y base del editor (la linea de arriba es la que ya trae la tira de pestanas)
    pub(super) fn nightwire_editor_frame(&self) -> Option<Div> {
        if !self.nightwire_tabs() || self.drawing_compact_part() {
            return None;
        }
        let show_tabs = self.editor_show_tabs();
        let top = (self.editor_title_offset(show_tabs) - 1.).max(0.);
        let frame = div()
            .absolute()
            .left_0()
            .right_0()
            .bottom_0()
            .top(px(top))
            .border_l_1()
            .border_r_1()
            .border_b_1()
            .rounded_bl(px(FRAME_RADIUS))
            .rounded_br(px(FRAME_RADIUS))
            .border_color(self.editor_part_border());
        // sin pestanas no hay linea de arriba asi que el marco se cierra solo
        Some(frame.when(top == 0., |frame| frame.border_t_1().rounded_tl(px(FRAME_RADIUS)).rounded_tr(px(FRAME_RADIUS))))
    }

    /// la barra inferior como una capsula con borde detras de sus elementos
    pub(super) fn nightwire_status_frame(&self, matches_shell: bool) -> Option<Div> {
        let (top, bottom) = if matches_shell { (0., 4.) } else { (2., 2.) };
        self.nightwire_chrome().then(|| div().absolute().left(px(4.)).right(px(4.)).top(px(top)).bottom(px(bottom)).border_1().rounded_full().border_color(self.editor_part_border()))
    }

    /// punto verde y texto cuando no hay ningun problema
    pub(super) fn nightwire_calm_problems(&self) -> impl gpui::IntoElement {
        div()
            .flex()
            .items_center()
            .gap(px(6.))
            .child(div().size(px(DOT_SIZE)).flex_none().rounded_full().bg(self.color("testing.iconPassed")))
            .child("No Problems")
    }

    /// el atajo para abrir archivos a la derecha del buscador de arriba
    pub(super) fn nightwire_search_hint(&self) -> Option<Div> {
        let item = self.keybindings.resolver.lookup_keybindings("workbench.action.quickOpen").first().copied()?;
        Some(div().flex_none().text_size(px(11.)).text_color(self.color("disabledForeground")).child(crate::keybindings::label(&item.keybinding)))
    }

    /// el nodo de la traza en el carril que queda entre el numero de linea y el codigo
    pub(super) fn nightwire_line_node(&self, lane_width: f32, line_height: f32) -> Div {
        let colors = self.trace_colors();
        div()
            .absolute()
            .left(px(((lane_width - NODE_SIZE) / 2.).max(0.)))
            .top(px(((line_height - NODE_SIZE) / 2.).max(0.)))
            .size(px(NODE_SIZE))
            .rounded_full()
            .border(px(1.5))
            .border_color(colors.node)
            .bg(colors.wire)
    }

    /// punto violeta antes del nombre de la vista activa del panel
    pub(super) fn nightwire_panel_dot(&self, title_height: f32) -> Div {
        div()
            .absolute()
            .left(px(6.))
            .top(px((title_height - DOT_SIZE) / 2.))
            .size(px(DOT_SIZE))
            .rounded_full()
            .bg(self.color("focusBorder"))
    }
}

//! nightwire las pestanas como marcos separados con las esquinas de arriba redondeadas

use gpui::{Div, InteractiveElement, SharedString, Styled, div, px};

use super::Workbench;
use crate::theme::EditorTabColors;

impl Workbench {
    /// sustituyen a las pestanas conectadas (alto contraste y modo compacto se quedan como estaban)
    pub(super) fn nightwire_tabs(&self) -> bool {
        self.connected_editor_tabs() && !self.theme.kind.is_high_contrast() && !self.compact_density()
    }

    /// violeta y rellena en la activa (linea gris en las demas)
    pub(super) fn nightwire_tab_frame(&self, active: bool, colors: EditorTabColors, group: SharedString) -> Div {
        let line = self.editor_part_border();
        let frame = div().absolute().left(px(2.)).right(px(2.)).top(px(4.)).border_t_1().border_l_1().border_r_1().rounded_tl(px(8.)).rounded_tr(px(8.));
        if active {
            let border = if self.editor_groups.drawing_inactive { line } else { self.color("focusBorder") };
            // llega hasta abajo para tapar la linea de la barra
            return frame.bottom_0().bg(colors.active_background.unwrap_or(self.color("editor.background"))).border_color(border);
        }
        let hover = colors.hover_background.unwrap_or_else(|| crate::theme::color_mix(self.color("foreground"), 0.06, self.tab_strip_background()));
        frame.bottom(px(1.)).border_color(line).group_hover(group, move |frame| frame.bg(hover))
    }
}

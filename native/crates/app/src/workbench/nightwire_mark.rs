//! nightwire el logo de la pantalla vacia que se dibuja solo

use std::time::Duration;

use gpui::{Animation, AnimationExt, BorderStyle, Bounds, Div, IntoElement, ParentElement, Pixels, Point, Styled, canvas, div, ease_out_quint, point, px, quad, size};

use super::Workbench;
use super::nightwire_trace::{Colors, stroke};

impl Workbench {
    /// el logo en los colores del tema en lugar de la marca de agua apagada
    pub(super) fn nightwire_mark(&self, watermark_size: f32) -> Div {
        // ocupa menos que la marca original para no dominar la pantalla
        let side = watermark_size * 0.7;
        let colors = self.trace_colors();
        let holder = div().size(px(side));
        if self.is_motion_reduced() {
            return holder.child(mark(colors, 1.));
        }
        // el estado de la animacion muere con el logo asi que vuelve a dibujarse cada vez que aparece
        let animation = Animation::new(Duration::from_millis(900)).with_easing(ease_out_quint());
        div().child(holder.with_animation("nightwire-mark", animation, move |holder, delta| holder.child(mark(colors, delta))))
    }
}

/// las medidas son las del viewbox de la maqueta (38 38 180 180)
fn mark(colors: Colors, progress: f32) -> impl IntoElement {
    canvas(
        |_, _, _| (),
        move |bounds, _, window, _| {
            let unit = bounds.size.width / 180.;
            let at = |x: f32, y: f32| bounds.origin + point(unit * (x - 38.), unit * (y - 38.));
            let line = [at(76., 184.), at(76., 74.), at(180., 182.), at(180., 72.)];
            stroke(window, &line, colors.wire, progress, unit * 14.);
            let ring = |center: Point<Pixels>| quad(Bounds::centered_at(center, size(unit * 42., unit * 42.)), unit * 21., colors.fill, unit * 8., colors.node, BorderStyle::Solid);
            window.paint_quad(ring(at(76., 190.)));
            window.paint_quad(ring(at(180., 66.)));
        },
    )
    .size_full()
}

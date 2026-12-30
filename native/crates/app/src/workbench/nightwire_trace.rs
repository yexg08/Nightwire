//! nightwire la traza violeta que une la fila del explorador con la pestana del archivo abierto

use std::cell::Cell;
use std::rc::Rc;
use std::time::Duration;

use gpui::{Animation, AnimationExt, AnyElement, BorderStyle, Bounds, Context, IntoElement, LineCap, LineJoin, ParentElement, PathBuilder, PathStyle, Pixels, Point, Rgba, ScrollHandle, StrokeOptions, Styled, Window, canvas, div, ease_out_quint, point, px, quad, size};
use serde_json::{Value, json};

use super::Workbench;
use super::layout::{Part, Position};
use super::search_view::SideBarView;
use crate::commands::Outcome;

/// la opcion que contribuye la extension de temas
const TRACE_SETTING: &str = "nightwire.trace.enabled";

/// where a traced element was painted, this frame and before its part drew again
#[derive(Default)]
pub(super) struct Slot {
    now: Cell<Option<Bounds<Pixels>>>,
    last: Cell<Option<Bounds<Pixels>>>,
}

/// the two ends of the trace
#[derive(Clone, Default)]
pub(super) struct Trace {
    pub(super) row: Rc<Slot>,
    pub(super) tab: Rc<Slot>,
}

#[derive(Clone, Copy)]
pub(super) struct Colors {
    pub(super) wire: Rgba,
    pub(super) fill: Rgba,
    pub(super) node: Rgba,
}

impl Workbench {
    /// el comando de la paleta que activa o quita la traza
    pub(super) fn register_trace_commands(&mut self) {
        self.commands.register("nightwire.toggleTrace", |workbench, _, _, cx| {
            let enabled = workbench.trace_enabled();
            workbench.update_setting(TRACE_SETTING, json!(!enabled));
            cx.notify();
            Outcome::done()
        });
    }

    /// activa mientras la opcion no diga lo contrario
    fn trace_enabled(&self) -> bool {
        self.setting(TRACE_SETTING) != Value::Bool(false)
    }

    /// los colores de la traza salen del tema activo
    pub(super) fn trace_colors(&self) -> Colors {
        Colors {
            wire: self.color("focusBorder"),
            fill: self.color("editor.background"),
            node: self.color("activityBarBadge.background"),
        }
    }

    /// called before the part that holds an end draws again (an end it no longer paints drops the trace)
    pub(super) fn trace_expire(&self, slot: &Rc<Slot>, cx: &mut Context<Self>) {
        slot.last.set(slot.now.take());
        let slot = slot.clone();
        let ping = self.root_ping.clone();
        cx.defer(move |cx| {
            if slot.now.get().is_none() && slot.last.take().is_some() {
                ping.update(cx, |_, cx| cx.notify());
            }
        });
    }

    /// records where its parent was painted and redraws the root when it moved
    pub(super) fn trace_tracker(&self, slot: Rc<Slot>) -> impl IntoElement {
        let ping = self.root_ping.clone();
        canvas(
            move |bounds, _, cx| {
                slot.now.set(Some(bounds));
                if slot.last.replace(Some(bounds)) != Some(bounds) {
                    let ping = ping.clone();
                    cx.defer(move |cx| ping.update(cx, |_, cx| cx.notify()));
                }
            },
            |_, _, _, _| {},
        )
        .absolute()
        .top_0()
        .left_0()
        .size_full()
    }

    /// the trace over the workbench, drawn again each time another file is opened
    pub(super) fn trace_overlay(&self) -> Option<AnyElement> {
        if !self.trace_enabled() || !self.is_part_visible(Part::SideBar) || self.side_bar_view != SideBarView::Explorer || self.arrangement().side_bar != Position::Left || self.drawer_moves_trace() {
            return None;
        }
        let model_id = self.editors.active()?.model_id;
        let colors = self.trace_colors();
        let trace = self.trace.clone();
        let tree = self.explorer.scroll.clone();
        let layer = div().absolute().top_0().left_0().size_full();
        if self.is_motion_reduced() {
            return Some(layer.child(wire(trace, tree, colors, 1.)).into_any_element());
        }
        let animation = Animation::new(Duration::from_millis(420)).with_easing(ease_out_quint());
        let drawn = layer.with_animation(("nightwire-trace", model_id as usize), animation, move |layer, delta| layer.child(wire(trace.clone(), tree.clone(), colors, delta)));
        Some(drawn.into_any_element())
    }
}

/// paints the line up to `progress` of its length once both ends are on screen
fn wire(trace: Trace, tree: ScrollHandle, colors: Colors, progress: f32) -> impl IntoElement {
    canvas(
        |_, _, _| (),
        move |_, _, window, _| {
            let (Some(row), Some(tab)) = (trace.row.now.get(), trace.tab.now.get()) else { return };
            let view = tree.bounds();
            let y = row.center().y;
            if y < view.top() || y > view.bottom() {
                return;
            }
            let chamfer = px(7.);
            let corner = px(5.);
            let start = point(row.right() - px(6.), y);
            let channel = view.right() + px(3.);
            let lane = tab.top() - px(2.);
            let end = point(tab.left() + px(18.), tab.top() + px(4.));
            // sin espacio entre las dos puntas la linea cruzaria los paneles
            if end.x < channel + chamfer + corner || y < lane + chamfer + corner {
                return;
            }
            let points = [
                start,
                point(channel - chamfer, y),
                point(channel, y - chamfer),
                point(channel, lane + corner),
                point(channel + corner, lane),
                point(end.x - corner, lane),
                point(end.x, lane + corner),
                end,
            ];
            stroke(window, &points, colors.wire, progress, px(1.75));
            node(window, start, colors);
            if progress >= 1. {
                node(window, end, colors);
            }
        },
    )
    .absolute()
    .top_0()
    .left_0()
    .size_full()
}

/// una polilinea redondeada pintada hasta `progress` de su largo
pub(super) fn stroke(window: &mut Window, points: &[Point<Pixels>], color: Rgba, progress: f32, width: Pixels) {
    let length = |a: Point<Pixels>, b: Point<Pixels>| f32::from(b.x - a.x).hypot(f32::from(b.y - a.y));
    let mut left = points.windows(2).map(|pair| length(pair[0], pair[1])).sum::<f32>() * progress;
    let options = StrokeOptions { line_width: f32::from(width), line_cap: LineCap::Round, line_join: LineJoin::Round, ..Default::default() };
    let mut builder = PathBuilder::stroke(width).with_style(PathStyle::Stroke(options));
    builder.move_to(points[0]);
    for pair in points.windows(2) {
        let (a, b) = (pair[0], pair[1]);
        let step = length(a, b);
        if step <= left {
            builder.line_to(b);
            left -= step;
            continue;
        }
        if step > 0. && left > 0. {
            let part = left / step;
            builder.line_to(point(a.x + (b.x - a.x) * part, a.y + (b.y - a.y) * part));
        }
        break;
    }
    if let Ok(path) = builder.build() {
        window.paint_path(path, color);
    }
}

fn node(window: &mut Window, center: Point<Pixels>, colors: Colors) {
    let bounds = Bounds::centered_at(center, size(px(7.), px(7.)));
    window.paint_quad(quad(bounds, px(3.5), colors.fill, px(1.5), colors.node, BorderStyle::Solid));
}

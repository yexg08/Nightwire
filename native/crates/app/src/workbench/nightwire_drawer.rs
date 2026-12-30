//! nightwire la barra lateral y la terminal entran deslizando y el editor se acomoda detras

use std::time::{Duration, Instant};

use super::Workbench;
use super::layout::{Arrangement, Part, Position};
use super::transition::cubic_bezier;

const DURATION: Duration = Duration::from_millis(280);

/// x y ancho alto
type Rect = [f32; 4];

#[derive(Default)]
pub(super) struct Drawer {
    /// donde se dibujo cada parte en el cuadro anterior
    last: Vec<(Part, Rect)>,
    /// de donde sale la animacion en curso
    from: Vec<(Part, Rect)>,
    started: Option<Instant>,
    /// lo que se mueve desplaza las pestanas o el explorador de lado
    sideways: bool,
}

/// la caja visible de una parte y (solo mientras entra) el lugar de su contenido dentro de ella
pub(super) struct Placement {
    pub(super) outer: Rect,
    pub(super) inner: Option<Rect>,
}

impl Drawer {
    /// empieza desde lo que ya esta en pantalla
    fn start(&mut self, part: Part) {
        // sin cuadro anterior es el primer dibujado y no hay nada que animar
        if self.last.is_empty() {
            return;
        }
        self.sideways = (self.moving() && self.sideways) || part != Part::Panel;
        self.from = self.last.clone();
        self.started = Some(Instant::now());
    }

    fn moving(&self) -> bool {
        self.started.is_some_and(|started| started.elapsed() < DURATION)
    }

    /// el avance ya suavizado o nada cuando termino
    pub(super) fn progress(&mut self) -> Option<f32> {
        let elapsed = self.started?.elapsed();
        if elapsed >= DURATION {
            self.started = None;
            return None;
        }
        Some(cubic_bezier(0.22, 1., 0.36, 1., elapsed.as_secs_f32() / DURATION.as_secs_f32()))
    }

    /// la que entra crece desde su borde con el contenido ya a tamano final (asi la terminal no se redimensiona)
    pub(super) fn place(&self, part: Part, target: Rect, arrangement: Arrangement, progress: Option<f32>) -> Placement {
        let Some(progress) = progress else { return Placement { outer: target, inner: None } };
        if let Some(&(_, from)) = self.from.iter().find(|(shown, _)| *shown == part) {
            return Placement { outer: mix(from, target, progress), inner: None };
        }
        let side = edge(part, arrangement);
        let [x, y, width, height] = target;
        let closed = match side {
            Position::Left => [x, y, 0., height],
            Position::Right => [x + width, y, 0., height],
            Position::Top => [x, y, width, 0.],
            Position::Bottom => [x, y + height, width, 0.],
        };
        let outer = mix(closed, target, progress);
        let inner = match side {
            Position::Left => [outer[2] - width, 0., width, height],
            Position::Top => [0., outer[3] - height, width, height],
            Position::Right | Position::Bottom => [0., 0., width, height],
        };
        Placement { outer, inner: Some(inner) }
    }

    pub(super) fn remember(&mut self, shown: Vec<(Part, Rect)>) {
        self.last = shown;
    }
}

/// el borde de la ventana al que pertenece cada parte
fn edge(part: Part, arrangement: Arrangement) -> Position {
    let opposite = |position| match position {
        Position::Left => Position::Right,
        Position::Right => Position::Left,
        Position::Top => Position::Bottom,
        Position::Bottom => Position::Top,
    };
    match part {
        Part::Panel => arrangement.panel,
        Part::SideBar | Part::ActivityBar => arrangement.side_bar,
        Part::AuxiliaryBar => opposite(arrangement.side_bar),
        Part::Editor => opposite(arrangement.panel),
    }
}

fn mix(from: Rect, to: Rect, progress: f32) -> Rect {
    std::array::from_fn(|index| from[index] + (to[index] - from[index]) * progress)
}

impl Workbench {
    pub(super) fn drawer_start(&mut self, part: Part) {
        // las pruebas de upstream miden posiciones justo despues de mostrar u ocultar
        if cfg!(test) || self.is_motion_reduced() {
            return;
        }
        self.part_grid.drawer.start(part);
    }

    /// la traza espera a que termine un movimiento que la desplaza
    pub(super) fn drawer_moves_trace(&self) -> bool {
        self.part_grid.drawer.sideways && self.part_grid.drawer.moving()
    }
}

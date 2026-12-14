// Minimal layer-shell client: a 36px top bar with an exclusive zone.
// Namespace follows the shell convention "<project>:<surface>" so users can
// target it with a niri `layer-rule { match namespace="^example:bar$" }`.
use gtk4::prelude::*;
use gtk4_layer_shell::{Edge, KeyboardMode, Layer, LayerShell};

fn main() -> gtk4::glib::ExitCode {
    let app = gtk4::Application::builder()
        .application_id("org.example.NiriBar")
        .build();
    app.connect_activate(|app| {
        let window = gtk4::ApplicationWindow::new(app);
        window.init_layer_shell();
        window.set_namespace(Some("example:bar"));
        window.set_layer(Layer::Top); // Top stays above the niri Overview; Bottom zooms out with it
        window.set_keyboard_mode(KeyboardMode::None);
        for edge in [Edge::Top, Edge::Left, Edge::Right] {
            window.set_anchor(edge, true);
        }
        window.set_height_request(36);
        window.auto_exclusive_zone_enable();
        window.set_child(Some(&gtk4::Label::new(Some("Hello niri"))));
        window.present();
    });
    app.run()
}

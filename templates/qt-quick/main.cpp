#include <QGuiApplication>
#include <QQmlApplicationEngine>

int main(int argc, char *argv[]) {
    QGuiApplication app(argc, argv);
    // The Wayland app_id is derived from the desktop file name.
    QGuiApplication::setDesktopFileName("org.example.NiriQtDemo");
    QGuiApplication::setApplicationName("niri-qt-demo");
    QQmlApplicationEngine engine;
    // Qt >= 6.5: engine.loadFromModule("NiriDemo", "Main"); (Qt 6.4 lacks it)
    engine.load(QUrl(u"qrc:/NiriDemo/Main.qml"_qs));
    return app.exec();
}

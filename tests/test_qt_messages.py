from ui import qt_messages as Q


def test_filters_only_known_harmless_messages():
    assert Q.should_suppress("QEventDispatcherWin32Private::registerTimer: Failed to create a precise timer with interval 20 ms, downgrading to a coarse one...")
    assert Q.should_suppress("QWindowsWindow::setGeometry: Unable to set geometry 516x405+454+230 on QWidgetWindow")
    assert not Q.should_suppress("QPainter::begin: Paint device returned engine == 0")
    assert not Q.should_suppress("")

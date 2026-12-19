// Tokyo Night Reborn — Anime Edition — Centered Neon Bracket Lockscreen Design
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a centered Moonlit Mist (#c0caf5) clock framed by subtle neon cyan
// (#7dcfff) and cyber violet (#bb9af7) corner brackets on Tokyo Indigo (#1a1b26).
// Edit here or with:
//   omarchy-shell lock editDesign my-tokyoanimecenter
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  // Stock Omarchy Tokyo Night Palette
  readonly property color tokyoIndigo: "#1a1b26"
  readonly property color midnightAlley: "#16161e"
  readonly property color selectionSlate: "#292e42"
  readonly property color raisedSurface: "#414868"
  readonly property color cardSurface: Qt.rgba(26 / 255, 27 / 255, 38 / 255, 0.90)
  readonly property color inputFill: Qt.rgba(22 / 255, 22 / 255, 30 / 255, 0.94)
  readonly property color softShadow: Qt.rgba(8 / 255, 9 / 255, 16 / 255, 0.62)
  readonly property color lavenderFog: "#a9b1d6"
  readonly property color moonlitMist: "#c0caf5"
  readonly property color mutedIndigo: "#565f89"
  readonly property color neonBlue: "#7aa2f7"
  readonly property color electricCyan: "#7dcfff"
  readonly property color cyberViolet: "#bb9af7"
  readonly property color sakuraRed: "#f7768e"
  readonly property color jadeGreen: "#9ece6a"

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  //  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Active Tokyo Night Reborn wallpaper with subtle midnight vignette
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.08
    dim: 0.16
    contrast: 0.04
    vignette: true
    vignetteTop: 0.24
    vignetteMiddle: 0.04
    vignetteBottom: 0.34
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered #c0caf5 Clock Card framed by subtle neon cyan & violet corner brackets
  Rectangle {
    id: centerCard
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(36, Math.min(72, lock.height * 0.056)))
    width: Math.max(clockCol.implicitWidth + 168, 590)
    height: clockCol.implicitHeight + 84
    radius: 2
    color: lock.cardSurface
    border.width: 2
    border.color: lock.raisedSurface
    clip: true

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.72
      shadowVerticalOffset: 10
    }

    // Inner hairline frame
    Rectangle {
      anchors.fill: parent
      anchors.margins: 8
      radius: 1
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.neonBlue, 0.36)
    }

    // Subtle Neon Cyan (top) & Cyber Violet (bottom) Corner Brackets
    Canvas {
      id: neonBrackets
      anchors.fill: parent
      onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)
        var pad = 12
        var arm = 30
        ctx.lineWidth = 2.4
        ctx.lineCap = "square"

        // Top-left & Top-right: Electric Cyan (#7dcfff)
        ctx.strokeStyle = "#7dcfff"
        ctx.beginPath()
        ctx.moveTo(pad, pad + arm)
        ctx.lineTo(pad, pad)
        ctx.lineTo(pad + arm, pad)
        ctx.moveTo(width - pad - arm, pad)
        ctx.lineTo(width - pad, pad)
        ctx.lineTo(width - pad, pad + arm)
        ctx.stroke()

        // Bottom-left & Bottom-right: Cyber Violet (#bb9af7)
        ctx.strokeStyle = "#bb9af7"
        ctx.beginPath()
        ctx.moveTo(pad, height - pad - arm)
        ctx.lineTo(pad, height - pad)
        ctx.lineTo(pad + arm, height - pad)
        ctx.moveTo(width - pad - arm, height - pad)
        ctx.lineTo(width - pad, height - pad)
        ctx.lineTo(width - pad, height - pad - arm)
        ctx.stroke()

        // Subtle inner corner pips
        ctx.fillStyle = "#7dcfff"
        ctx.fillRect(pad + 6, pad + 6, 4, 4)
        ctx.fillStyle = "#7aa2f7"
        ctx.fillRect(width - pad - 10, pad + 6, 4, 4)
        ctx.fillStyle = "#bb9af7"
        ctx.fillRect(pad + 6, height - pad - 10, 4, 4)
        ctx.fillStyle = "#f7768e"
        ctx.fillRect(width - pad - 10, height - pad - 10, 4, 4)
      }
      onWidthChanged: requestPaint()
      onHeightChanged: requestPaint()
    }

    Column {
      id: clockCol
      anchors.centerIn: parent
      spacing: 10

      // Cyber eyebrow
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 14

        Rectangle {
          width: 28; height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.electricCyan
        }

        Text {
          text: "TOKYO NIGHT  //  REBORN  •  東京"
          textFormat: Text.PlainText
          color: lock.lavenderFog
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.86)
          font.weight: Font.Bold
          font.letterSpacing: 3.0
        }

        Rectangle {
          width: 28; height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.cyberViolet
        }
      }

      // Centered Moonlit Mist (#c0caf5) Clock with Electric Cyan Colon
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 8

        Text {
          text: lock.clock("HH")
          textFormat: Text.PlainText
          color: lock.moonlitMist
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.6)
          font.weight: Font.ExtraBold
          font.letterSpacing: 6
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.electricCyan
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.0)
          font.weight: Font.Bold
          anchors.verticalCenter: parent.verticalCenter
        }

        Text {
          text: lock.clock("mm")
          textFormat: Text.PlainText
          color: lock.moonlitMist
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.6)
          font.weight: Font.ExtraBold
          font.letterSpacing: 6
        }
      }

      // Neon Torii & Horizon Accent Bar
      Canvas {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 340
        height: 26
        onPaint: {
          var ctx = getContext("2d")
          ctx.clearRect(0, 0, width, height)
          var cy = height / 2

          // Left Cyan -> Blue rail
          var gL = ctx.createLinearGradient(8, 0, 146, 0)
          gL.addColorStop(0, "rgba(125,207,255,0.12)")
          gL.addColorStop(1, "#7dcfff")
          ctx.fillStyle = gL
          ctx.fillRect(8, cy - 1, 138, 2)

          // Right Violet -> Blue rail
          var gR = ctx.createLinearGradient(194, 0, 332, 0)
          gR.addColorStop(0, "#bb9af7")
          gR.addColorStop(1, "rgba(187,154,247,0.12)")
          ctx.fillStyle = gR
          ctx.fillRect(194, cy - 1, 138, 2)

          // Central neon cyber diamond
          ctx.beginPath()
          ctx.moveTo(170, cy - 8)
          ctx.lineTo(178, cy)
          ctx.lineTo(170, cy + 8)
          ctx.lineTo(162, cy)
          ctx.closePath()
          ctx.fillStyle = "#16161e"
          ctx.fill()
          ctx.strokeStyle = "#7aa2f7"
          ctx.lineWidth = 1.6
          ctx.stroke()

          ctx.fillStyle = "#f7768e"
          ctx.fillRect(168, cy - 2, 4, 4)
        }
      }

      // Date readout
      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: (lock.date("dddd") + "  •  " + lock.date("MMMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.lavenderFog
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 1.02)
        font.weight: Font.DemiBold
        font.letterSpacing: 2.6
      }

      // Live weather readout
      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.electricCyan
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.92)
        font.weight: Font.DemiBold
        font.letterSpacing: 2.0
      }
    }
  }

  // 3. Centered Midnight Alley Password Field & Status Strip
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.16)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 376
      height: 50
      radius: 2
      outlineThickness: 2
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("ENTER PASSCODE")
      color: lock.inputFill
      textColor: lock.moonlitMist
      mutedColor: lock.mutedIndigo
      accentColor: lock.neonBlue
      errorColor: lock.sakuraRed
      outlineColor: lock.activeInput ? lock.electricCyan : lock.raisedSurface
      outlineErrorColor: lock.sakuraRed
    }

    Binding {
      target: field.input
      property: "color"
      value: field.revealed ? lock.moonlitMist : lock.lavenderFog
    }

    Rectangle {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 1
      width: statusText.implicitWidth + 32
      height: 28
      radius: 2
      color: lock.cardSurface
      border.width: 1
      border.color: lock.failedAttempts > 0 ? lock.sakuraRed : lock.withAlpha(lock.cyberViolet, 0.58)

      Text {
        id: statusText
        anchors.centerIn: parent
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "1 AUTHENTICATION FAILURE" : "%1 AUTHENTICATION FAILURES").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  //  35.68°N 139.65°E  •  PRESS ENTER")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.sakuraRed : lock.lavenderFog
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.84)
        font.weight: Font.Bold
        font.letterSpacing: 2.2
      }
    }
  }
}

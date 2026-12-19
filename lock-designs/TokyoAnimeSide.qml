// Tokyo Night Reborn — Anime Edition — Asymmetric Side-Aligned Cyberpunk HUD Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchored bottom-left with a cyberpunk anime HUD spec readout accented in
// Neon Blue (#7aa2f7) and Sakura Red (#f7768e) on Tokyo Indigo (#1a1b26).
// Edit here or with:
//   omarchy-shell lock editDesign my-tokyoanimeside
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  readonly property int marginX: Math.round(Math.max(48, width * 0.052))
  readonly property int marginY: Math.round(Math.max(44, height * 0.062))
  readonly property int panelWidth: Math.min(460, Math.round(width * 0.33))

  // Stock Omarchy Tokyo Night Palette
  readonly property color tokyoIndigo: "#1a1b26"
  readonly property color midnightAlley: "#16161e"
  readonly property color selectionSlate: "#292e42"
  readonly property color raisedSurface: "#414868"
  readonly property color hudPanel: Qt.rgba(26 / 255, 27 / 255, 38 / 255, 0.91)
  readonly property color alleyStrip: Qt.rgba(22 / 255, 22 / 255, 30 / 255, 0.95)
  readonly property color softShadow: Qt.rgba(6 / 255, 7 / 255, 14 / 255, 0.60)
  readonly property color lavenderFog: "#a9b1d6"
  readonly property color moonlitMist: "#c0caf5"
  readonly property color mutedIndigo: "#565f89"
  readonly property color neonBlue: "#7aa2f7"
  readonly property color electricCyan: "#7dcfff"
  readonly property color cyberViolet: "#bb9af7"
  readonly property color sakuraRed: "#f7768e"
  readonly property color jadeGreen: "#9ece6a"
  readonly property color amberGold: "#e0af68"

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
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Crisp Tokyo Night Reborn wallpaper backdrop
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.03
    dim: 0.10
    contrast: 0.03
    vignette: true
    vignetteTop: 0.16
    vignetteMiddle: 0.0
    vignetteBottom: 0.28
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Top-Left Cyberpunk Anime HUD Coordinates & Status Badge
  Rectangle {
    anchors.left: parent.left
    anchors.top: parent.top
    anchors.leftMargin: lock.marginX
    anchors.topMargin: Math.round(lock.marginY * 0.78)
    opacity: lock.snapshotMode ? 0 : 1
    width: topBadgeRow.implicitWidth + 28
    height: 32
    radius: 2
    color: lock.hudPanel
    border.width: 1
    border.color: lock.raisedSurface

    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      width: 4
      color: lock.activeInput ? lock.sakuraRed : lock.neonBlue
    }

    Row {
      id: topBadgeRow
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: 2
      spacing: 10

      Rectangle {
        width: 7
        height: 7
        anchors.verticalCenter: parent.verticalCenter
        color: lock.sakuraRed
      }

      Text {
        text: lock.fingerprintConfigured ? "󰆠" : "󰌾"
        textFormat: Text.PlainText
        color: lock.neonBlue
        font.family: Style.font.family
        font.pixelSize: Style.font.subtitle
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: lock.fingerprintConfigured
          ? lock.fingerprintHint(lock.tr("BIOMETRIC READY")).toUpperCase()
          : "TOKYO  //  35.68°N 139.65°E  //  CYBER HUD"
        textFormat: Text.PlainText
        color: lock.moonlitMist
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.86)
        font.weight: Font.Bold
        font.letterSpacing: 2.2
        anchors.verticalCenter: parent.verticalCenter
      }
    }
  }

  // 3. Asymmetric Bottom-Left Cyberpunk HUD Spec Column
  Rectangle {
    id: hudBlock
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.panelWidth
    height: blockCol.implicitHeight + 52
    radius: 2
    color: lock.hudPanel
    border.width: 2
    border.color: lock.raisedSurface

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.68
      shadowVerticalOffset: 10
    }

    // Left vertical neon HUD spine (Neon Blue -> Sakura Red when typing)
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      anchors.margins: 5
      width: 4
      color: lock.activeInput ? lock.sakuraRed : lock.neonBlue
    }

    // Inner hairline frame
    Rectangle {
      anchors.fill: parent
      anchors.margins: 5
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.selectionSlate, 0.92)
    }

    // Right-edge neon telemetry pips
    Rectangle { x: parent.width - 14; y: 10; width: 5; height: 5; color: lock.sakuraRed }
    Rectangle { x: parent.width - 14; y: parent.height - 15; width: 5; height: 5; color: lock.neonBlue }

    Column {
      id: blockCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 28
      anchors.rightMargin: 24
      spacing: 12

      // Header HUD telemetry row
      Row {
        visible: !lock.hideTime
        width: parent.width
        spacing: 10

        Rectangle {
          width: 6
          height: 6
          anchors.verticalCenter: parent.verticalCenter
          color: lock.sakuraRed
        }

        Text {
          text: "TOKYO NIGHT // REBORN"
          textFormat: Text.PlainText
          color: lock.lavenderFog
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Bold
          font.letterSpacing: 2.4
        }

        Item { width: 4; height: 1 }

        Text {
          text: "UNIT-01"
          textFormat: Text.PlainText
          color: lock.neonBlue
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Bold
          font.letterSpacing: 2.0
        }
      }

      // Large Moonlit Mist Clock (HH:mm)
      Text {
        visible: !lock.hideTime
        width: parent.width
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.moonlitMist
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 5.6)
        font.weight: Font.ExtraBold
        font.letterSpacing: 5
        minimumPixelSize: 28
        fontSizeMode: Text.HorizontalFit
        lineHeight: 0.94
      }

      // Cyberpunk Neon Spec Readout Strip
      Rectangle {
        visible: !lock.hideTime
        width: parent.width
        height: 28
        color: lock.alleyStrip
        border.width: 1
        border.color: lock.raisedSurface

        Row {
          anchors.left: parent.left
          anchors.leftMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 5

          Rectangle { width: 4; height: 14; color: lock.neonBlue }
          Rectangle { width: 3; height: 14; color: lock.sakuraRed }
          Rectangle { width: 2; height: 14; color: lock.electricCyan }

          Item { width: 4; height: 1 }

          Text {
            text: "SYNC // #1A1B26"
            textFormat: Text.PlainText
            color: lock.moonlitMist
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Bold
            font.letterSpacing: 1.6
            anchors.verticalCenter: parent.verticalCenter
          }
        }

        Row {
          anchors.right: parent.right
          anchors.rightMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 6

          Text {
            text: "東京 ◈ REBORN"
            textFormat: Text.PlainText
            color: lock.sakuraRed
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.74)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
          }

          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.neonBlue }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.electricCyan }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.cyberViolet }
        }
      }

      // Date + live weather column
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("dddd") + "  //  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.lavenderFog
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.94)
          font.weight: Font.DemiBold
          font.letterSpacing: 2.0
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.neonBlue
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.DemiBold
          font.letterSpacing: 1.8
        }
      }

      // Midnight Alley password field
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 46
        radius: 2
        outlineThickness: 2
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("PASSCODE")
        color: lock.alleyStrip
        textColor: lock.moonlitMist
        mutedColor: lock.mutedIndigo
        accentColor: lock.neonBlue
        errorColor: lock.sakuraRed
        outlineColor: lock.activeInput ? lock.sakuraRed : lock.raisedSurface
        outlineErrorColor: lock.sakuraRed
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.moonlitMist : lock.lavenderFog
      }

      // Footer status row
      Row {
        width: parent.width
        spacing: 8
        opacity: lock.snapshotMode ? 0 : 1

        Rectangle {
          width: 12
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.failedAttempts > 0 ? lock.sakuraRed : lock.neonBlue
        }

        Text {
          text: lock.failedAttempts > 0
            ? lock.tr(lock.failedAttempts === 1 ? "1 AUTHENTICATION FAILURE" : "%1 AUTHENTICATION FAILURES").arg(lock.failedAttempts)
            : (lock.userName.toUpperCase() + "  •  UNLOCK / ENTER")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.sakuraRed : lock.lavenderFog
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.DemiBold
          font.letterSpacing: 1.6
        }
      }
    }
  }
}

#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import subprocess
import json
import os
import re
import time
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0f172a">
<title>OpenStick Control</title>
<script defer src="/alpine.min.js"></script>
<style>
  :root {
    --bg: #0f172a; --surface: #1e293b; --surface2: #0b1120;
    --border: rgba(255,255,255,0.09); --border-hi: rgba(255,255,255,0.2);
    --text: #f8fafc; --muted: #94a3b8;
    --green: #10b981; --red: #ef4444; --amber: #f59e0b;
    --blue: #3b82f6; --purple: #8b5cf6; --sky: #38bdf8;
    --r-card: 16px; --r-btn: 11px;
  }
  [data-theme="light"] {
    --bg: #f1f5f9; --surface: #ffffff; --surface2: #f8fafc;
    --border: rgba(15,23,42,0.1); --border-hi: rgba(15,23,42,0.22);
    --text: #0f172a; --muted: #475569;
    --green: #059669; --red: #dc2626; --amber: #d97706;
    --blue: #2563eb; --purple: #7c3aed; --sky: #0284c7;
  }
  [x-cloak] { display: none !important; }
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text);
    line-height: 1.4; padding: 12px 12px 76px;
    transition: background .2s, color .2s;
  }
  .container { max-width: 560px; margin: 0 auto; }

  /* Header */
  .header { margin-bottom: 12px; }
  .header-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; }
  .brand { display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 16px; }
  .sig-bars { display: flex; align-items: flex-end; gap: 2.5px; height: 16px; }
  .sig-bars span { width: 3.5px; border-radius: 2px; background: var(--border-hi); display: block; }
  .sig-bars span:nth-child(1){height:5px} .sig-bars span:nth-child(2){height:9px}
  .sig-bars span:nth-child(3){height:12px} .sig-bars span:nth-child(4){height:16px}
  .sig-bars span.on { background: var(--green); }
  .actions { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  .pill { font-size: 11.5px; font-weight: 600; padding: 5px 10px; border-radius: 999px; background: var(--surface); border: 1px solid var(--border); color: var(--muted); cursor: pointer; }
  .pill:disabled { opacity: .5; cursor: not-allowed; }
  .pill.ok { color: var(--green); border-color: rgba(16,185,129,.35); cursor: default; }
  .pill.hs-on { color: var(--green); border-color: rgba(16,185,129,.4); background: rgba(16,185,129,.12); }
  .pill.hs-off { color: var(--muted); }
  .pill.warn { color: var(--amber); border-color: rgba(245,158,11,.35); }
  .pill.danger { color: var(--red); border-color: rgba(239,68,68,.35); }
  .theme-btn { width: 30px; height: 30px; border-radius: 50%; border: 1px solid var(--border); background: var(--surface); color: var(--text); font-size: 14px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }

  /* Stats Bar */
  .stats-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 12px; }
  .stat-box { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 9px 11px; }
  .stat-lbl { font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
  .stat-val { font-size: 13px; font-weight: 700; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  /* Workspace & Cards */
  .workspace { display: flex; flex-direction: column; gap: 12px; }
  .hw-col { display: flex; flex-direction: column; gap: 12px; }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-card); padding: 14px; display: flex; flex-direction: column; }
  .card-title { font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }

  /* Buttons & Inputs */
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .row { display: flex; gap: 8px; }
  .btn { width: 100%; min-height: 40px; padding: 8px 11px; border-radius: var(--r-btn); border: 1px solid var(--border); background: var(--surface2); color: var(--text); font-size: 13px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 6px; transition: opacity .15s, transform .08s; }
  .btn:active { transform: scale(.98); }
  .btn:disabled { opacity: .45; cursor: not-allowed; }
  .b-green { background: rgba(16,185,129,.16); border-color: rgba(16,185,129,.35); color: var(--green); }
  .b-red { background: rgba(239,68,68,.15); border-color: rgba(239,68,68,.35); color: var(--red); }
  .b-red-solid { background: var(--red); border-color: var(--red); color: #fff; }
  .b-amber { background: rgba(245,158,11,.16); border-color: rgba(245,158,11,.35); color: var(--amber); }
  .b-blue { background: rgba(59,130,246,.16); border-color: rgba(59,130,246,.35); color: var(--blue); }
  .b-gray { background: var(--surface2); border-color: var(--border-hi); color: var(--muted); }
  input { width: 100%; background: var(--surface2); border: 1px solid var(--border-hi); border-radius: var(--r-btn); padding: 9px 11px; color: var(--text); font-size: 14px; font-family: inherit; }
  input:focus { outline: none; border-color: var(--blue); }
  .chips { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 4px; margin-bottom: 8px; scrollbar-width: none; }
  .chips::-webkit-scrollbar { display: none; }
  .chip { flex-shrink: 0; background: var(--surface2); border: 1px solid var(--border); color: var(--muted); border-radius: 999px; padding: 5px 11px; font-size: 12px; font-weight: 600; cursor: pointer; }
  .chip:hover { border-color: var(--border-hi); color: var(--text); }

  /* USSD */
  .ussd-box { background: var(--surface2); border: 1px solid var(--border); border-radius: 11px; padding: 10px 12px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; line-height: 1.45; min-height: 82px; max-height: 150px; overflow-y: auto; white-space: pre-wrap; word-break: break-word; margin-bottom: 9px; }
  .ussd-box.err { border-color: rgba(239,68,68,.45); color: var(--red); }
  .dial-input { font-family: ui-monospace, monospace; font-size: 16px; font-weight: 700; text-align: center; letter-spacing: .04em; margin-bottom: 8px; }
  .keypad { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-bottom: 9px; }
  .key { background: var(--surface2); border: 1px solid var(--border); color: var(--text); border-radius: 10px; padding: 9px 0; font-size: 16px; font-weight: 700; cursor: pointer; }
  .key:active { background: var(--border-hi); }

  /* SMS */
  .sms-compose { display: flex; flex-direction: column; gap: 6px; margin-bottom: 10px; }
  .sms-feed { min-height: calc(100vh - 290px); max-height: calc(100vh - 290px); overflow-y: auto; }
  .thread-item { display: flex; align-items: center; gap: 10px; background: var(--surface2); border: 1px solid var(--border); border-radius: 11px; padding: 9px 11px; cursor: pointer; min-width: 0; }
  .thread-item:hover { border-color: var(--border-hi); }
  .avatar { width: 34px; height: 34px; border-radius: 50%; background: rgba(59,130,246,.2); color: var(--sky); font-weight: 700; font-size: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .thread-body { flex: 1; min-width: 0; }
  .thread-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .thread-sender { font-weight: 700; font-size: 13.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .thread-time { font-size: 11px; color: var(--muted); flex-shrink: 0; }
  .thread-preview { font-size: 12.5px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .thread-badge { background: var(--blue); color: #fff; font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 999px; }
  .msg { background: var(--surface2); border: 1px solid var(--border); border-radius: 11px; padding: 9px 11px; }
  .msg.sent { border-color: rgba(16,185,129,.3); }
  .msg-top { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); margin-bottom: 4px; }
  .msg-text { font-size: 13px; white-space: pre-wrap; word-break: break-word; }
  .x-btn { background: none; border: none; color: var(--red); font-weight: 700; cursor: pointer; margin-left: 6px; }

  /* Hardware Switches & Lists */
  .switch-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }
  .switch-lbl { display: block; font-size: 13.5px; font-weight: 600; }
  .switch-sub { display: block; font-size: 11.5px; color: var(--muted); }
  .switch { position: relative; display: inline-block; width: 44px; height: 24px; flex-shrink: 0; }
  .switch input { opacity: 0; width: 0; height: 0; }
  .slider { position: absolute; cursor: pointer; inset: 0; background: var(--border-hi); border-radius: 999px; transition: .2s; }
  .slider:before { position: absolute; content: ""; height: 18px; width: 18px; left: 3px; bottom: 3px; background: #fff; border-radius: 50%; transition: .2s; }
  .switch input:checked + .slider { background: var(--green); }
  .switch input:checked + .slider.blue { background: var(--blue); }
  .switch input:checked + .slider:before { transform: translateX(20px); }
  .list-scroll { display: flex; flex-direction: column; gap: 5px; max-height: 145px; overflow-y: auto; margin-bottom: 8px; }
  .list-item { display: flex; justify-content: space-between; align-items: center; gap: 6px; background: var(--surface2); border: 1px solid var(--border); border-radius: 9px; padding: 6px 9px; font-size: 12.5px; }
  .term-mini { background: var(--surface2); border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11.5px; line-height: 1.4; color: var(--muted); white-space: pre-wrap; word-break: break-word; min-height: 54px; max-height: 100px; overflow-y: auto; margin-top: auto; }

  /* Modals, Toasts & Mobile Nav */
  .modal-backdrop { position: fixed; inset: 0; background: rgba(2,6,23,.75); display: flex; align-items: center; justify-content: center; padding: 16px; z-index: 50; }
  .modal-card { background: var(--surface); border: 1px solid var(--border-hi); border-radius: 18px; padding: 18px; max-width: 390px; width: 100%; }
  .modal-icon { font-size: 26px; margin-bottom: 6px; }
  .modal-title { font-size: 16px; font-weight: 700; margin-bottom: 6px; }
  .modal-body { font-size: 13.5px; color: var(--muted); margin-bottom: 14px; line-height: 1.45; }
  .modal-actions { display: flex; gap: 8px; flex-wrap: wrap; }
  .toast-wrap { position: fixed; bottom: 68px; left: 50%; transform: translateX(-50%); display: flex; flex-direction: column; gap: 6px; z-index: 60; pointer-events: none; }
  .toast { background: var(--surface); border: 1px solid var(--border-hi); padding: 8px 15px; border-radius: 999px; font-size: 12.5px; font-weight: 600; box-shadow: 0 8px 24px rgba(0,0,0,.35); text-align: center; }
  .toast.ok { border-color: var(--green); color: var(--green); }
  .toast.err { border-color: var(--red); color: var(--red); }
  .bottom-nav { position: fixed; bottom: 0; left: 0; right: 0; background: var(--surface); border-top: 1px solid var(--border); display: grid; grid-template-columns: repeat(3, 1fr); padding: 6px 8px; z-index: 40; }
  .bottom-nav button { background: none; border: none; color: var(--muted); display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px; font-weight: 600; cursor: pointer; padding: 4px 0; }
  .bottom-nav button .ico { font-size: 16px; }
  .bottom-nav button.active { color: var(--blue); }
  .hide-mobile { display: none; }

  /* Desktop / Tablet Responsive Layout */
  @media (min-width: 900px) {
    body { padding: 18px 22px 28px; }
    .container { max-width: 1380px; }
    .bottom-nav { display: none; }
    .toast-wrap { bottom: 18px; }
    .hide-mobile { display: flex !important; }
    .stats-grid { grid-template-columns: repeat(4, 1fr); gap: 12px; }
    .workspace { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 14px; align-items: stretch; }
    .sms-feed { flex: 1; min-height: 310px; max-height: 360px; }
    .hw-col { grid-column: 1 / -1; display: grid !important; grid-template-columns: repeat(2, 1fr); gap: 14px; align-items: stretch; }
  }
  @media (min-width: 1260px) {
    .hw-col { grid-template-columns: repeat(4, 1fr); }
  }
</style>
</head>
<body x-data="modemApp()" x-init="init()" @keydown.escape.window="closeModal()">
<div class="container">

  <div class="header">
    <div class="header-top">
      <div class="brand">
        <div class="sig-bars" :title="status.signal + '%'">
          <span :class="status.signal >= 10 && 'on'"></span>
          <span :class="status.signal >= 35 && 'on'"></span>
          <span :class="status.signal >= 60 && 'on'"></span>
          <span :class="status.signal >= 85 && 'on'"></span>
        </div>
        <span x-text="status.operator">Connecting...</span>
        <span class="pill ok" x-text="status.tech + ' · ' + status.signal + '%'"></span>
      </div>
      <div class="actions">
        <button class="pill" :class="status.hotspot_active ? 'hs-on' : 'hs-off'"
          @click="toggleHotspot()" :disabled="busyHotspot"
          x-text="busyHotspot ? 'Wi-Fi...' : (status.hotspot_active ? 'Hotspot ON ●' : 'Hotspot OFF ○')"></button>
        <button class="pill warn" @click="toggleMode()" :disabled="busyMode"
          x-text="busyMode ? 'Switching...' : 'Net: ' + status.mode + ' ⇄'"></button>
        <button class="pill danger" @click="rebootDevice()" :disabled="busyReboot" title="Reboot or Shutdown OpenStick"
          x-text="busyReboot ? '...' : '⏻ Power'"></button>
        <button type="button" class="theme-btn" @click="toggleTheme()"
          :title="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
          x-text="theme === 'dark' ? '☀️' : '🌙'"></button>
      </div>
    </div>
  </div>

  <div class="stats-grid">
    <div class="stat-box">
      <div class="stat-lbl">RF Signal</div>
      <div class="stat-val" x-text="status.rf"></div>
    </div>
    <div class="stat-box">
      <div class="stat-lbl">Cell Tower</div>
      <div class="stat-val" x-text="status.cell"></div>
    </div>
    <div class="stat-box">
      <div class="stat-lbl">Power / Temp</div>
      <div class="stat-val" x-text="status.power + ' · ' + status.temp"></div>
    </div>
    <div class="stat-box">
      <div class="stat-lbl">IP / RAM</div>
      <div class="stat-val" :title="(status.ip || 'No IP') + ' · ' + status.sys" x-text="(status.ip || 'No IP') + ' · ' + status.sys"></div>
    </div>


  </div>

  <div class="workspace">
    <!-- Column 1: USSD -->
    <div class="card" :class="tab!=='ussd' && 'hide-mobile'">
      <div class="card-title">
        <span>USSD Session · <strong style="color:var(--green);" x-text="ussdState"></strong></span>
        <button type="button" class="chip" style="padding:3px 10px; font-size:11px;" @click="clearUssd()">Clear</button>
      </div>

      <div class="ussd-box" :class="ussdError && 'err'" x-text="ussdOutput"></div>

      <div class="chips">
        <!-- Add your own codes as many as you want here in same format. -->
        <span class="chip" @click="quickUssd('*100#')">*100# My No.</span>
        <span class="chip" @click="quickUssd('*1345#')">*1345# Balance</span>
      </div>

      <input type="text" class="dial-input" x-model="ussdCode" @keydown.enter="sendUssd('auto')" placeholder="*123# or reply...">

      <div class="keypad">
        <template x-for="k in ['1','2','3','4','5','6','7','8','9','*','0','#']">
          <button type="button" class="key" @click="ussdCode += k" x-text="k"></button>
        </template>
      </div>

      <div class="row">
        <button type="button" class="btn b-gray" style="flex:0.42;" @click="ussdCode = ussdCode.slice(0,-1)" title="Backspace">⌫</button>
        <button type="button" class="btn" :class="ussdState === 'user-response' && !(ussdCode.startsWith('*') && ussdCode.endsWith('#')) ? 'b-blue' : 'b-green'"
          :disabled="busyUssd" @click="sendUssd('auto')"
          x-text="busyUssd ? 'Sending...' : (ussdState === 'user-response' && !(ussdCode.startsWith('*') && ussdCode.endsWith('#')) ? 'Send Reply' : 'Send USSD')"></button>
        <button type="button" class="btn b-red" style="flex:0.55;" @click="cancelUssd()" title="End USSD Session">Cancel</button>
      </div>
    </div>

    <!-- Column 2: SMS -->
    <div class="card" :class="tab!=='sms' && 'hide-mobile'">
      <div class="card-title">
        <div style="display:flex; align-items:center; gap:7px; min-width:0;">
          <button type="button" class="chip" style="padding:3px 9px; font-size:11px; color:var(--sky); margin:0;"
            x-show="activeThread" @click="activeThread = null">← Chats</button>
          <span x-text="activeThread ? activeThread : ('Messages (' + smsThreads.length + ')')"></span>
        </div>
        <div style="display:flex; gap:6px;">
          <button type="button" class="chip" style="padding:3px 10px; font-size:11px; margin:0;" @click="loadSms()">↻ Refresh</button>
          <button type="button" class="chip" style="padding:3px 10px; font-size:11px; color:var(--red); margin:0;"
            @click="clearAllSms()" x-show="!activeThread && smsList.length">Clear All</button>
        </div>
      </div>

      <div class="sms-compose">
        <div class="row">
          <input type="text" x-model="smsNumber" placeholder="1000" style="flex:0.75;">
          <input type="text" x-model="smsText" @keydown.enter="sendSms()" placeholder="Message (e.g. BAL)" style="flex:1.6;">
          <button type="button" class="btn b-green" style="flex:0 0 auto; width:auto; padding:0 16px;" :disabled="busySms" @click="sendSms()">Send</button>
        </div>
        <div x-show="smsNotice" :style="'font-size:12.5px; font-weight:600; color:' + (smsOk ? 'var(--green)' : 'var(--red)')" x-text="smsNotice"></div>
      </div>

      <div class="sms-feed">
        <div x-show="!smsList.length" style="color:var(--muted); font-size:13px; padding:24px 0; text-align:center;">
          No messages stored on modem/SIM.
        </div>

        <!-- Thread List -->
        <div x-show="smsList.length && !activeThread" style="display:flex; flex-direction:column; gap:8px;">
          <template x-for="t in smsThreads" :key="t.sender">
            <div class="thread-item" @click="openThread(t.sender)">
              <div class="avatar" x-text="(t.sender || '?').slice(0, 2).toUpperCase()"></div>
              <div class="thread-body">
                <div class="thread-top">
                  <span class="thread-sender" x-text="t.sender"></span>
                  <span class="thread-time" x-text="t.latestTime"></span>
                </div>
                <div class="thread-preview" x-text="(t.latestState === 'sent' ? 'You: ' : '') + t.latestText"></div>
              </div>
              <span class="thread-badge" x-text="t.count"></span>
            </div>
          </template>
        </div>

        <!-- Active Chat Thread -->
        <div x-show="activeThread" style="display:flex; flex-direction:column; gap:8px;">
          <template x-for="m in activeMessages" :key="m.id">
            <div class="msg" :class="m.state === 'sent' && 'sent'">
              <div class="msg-top">
                <span><strong style="color:var(--text)" x-text="m.state === 'sent' ? 'You' : m.number"></strong> · <span x-text="m.state"></span></span>
                <span><span x-text="m.time"></span> <button type="button" class="x-btn" @click="delSms(m.id)">✕</button></span>
              </div>
              <div class="msg-text" x-text="m.text"></div>
            </div>
          </template>
        </div>
      </div>
    </div>


    <!-- Hardware Row (USB, Bluetooth, Wi-Fi, GPS) -->
    <div class="hw-col" :class="tab!=='hw' && 'hide-mobile'">

      <!-- USB Mode Card -->
      <div class="card">
        <div class="card-title">
          <span>USB Port · <strong style="color:var(--sky);" x-text="usbInfo.mode"></strong></span>
          <button type="button" class="chip" style="padding:3px 10px; font-size:11px;" @click="fetchUsb('status')" :disabled="busyUsb">↻</button>
        </div>
        <div class="switch-row">
          <div>
            <span class="switch-lbl" x-text="usbInfo.is_host ? 'USB Host Mode (OTG)' : 'USB Gadget Mode (PC)'"></span>
            <span class="switch-sub" x-text="usbInfo.is_host ? 'Powers external USB devices' : 'USB Ethernet / ADB to PC'"></span>
          </div>
          <label class="switch">
            <input type="checkbox" :checked="usbInfo.is_host" :disabled="busyUsb"
              @change="setUsbMode($event.target.checked ? 'host' : 'gadget'); $event.target.checked = usbInfo.is_host">
            <span class="slider blue"></span>
          </label>
        </div>
        <div class="term-mini" x-text="usbInfo.details"></div>
      </div>

      <!-- Bluetooth Card -->
      <div class="card">
        <div class="card-title">
          <span>Bluetooth · <strong :style="'color:' + (btInfo.powered ? 'var(--sky)' : 'var(--muted)')" x-text="btInfo.powered ? (btInfo.bound_mac ? 'Connected' : 'ON') : 'OFF'"></strong></span>
          <button type="button" class="chip" style="padding:3px 10px; font-size:11px;" x-show="btInfo.powered" @click="btAction('scan')" :disabled="busyBt" x-text="busyBtScan ? 'Scanning...' : '🔍 Scan'"></button>
        </div>
        <div class="switch-row">
          <div>
            <span class="switch-lbl" x-text="btInfo.powered ? 'Bluetooth Enabled' : 'Bluetooth Disabled'"></span>
            <span class="switch-sub" x-text="btInfo.powered ? 'Discoverable & pairable' : 'Turn on to scan or pair devices'"></span>
          </div>
          <label class="switch">
            <input type="checkbox" :checked="btInfo.powered" :disabled="busyBt"
              @change="btAction($event.target.checked ? 'on' : 'off')">
            <span class="slider blue"></span>
          </label>
        </div>
        <template x-if="btInfo.powered">
          <div style="display:flex; flex-direction:column; flex:1;">
            <div class="list-scroll" x-show="btInfo.devices && btInfo.devices.length">
              <template x-for="d in btInfo.devices" :key="d.mac">
                <div class="list-item">
                  <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" x-text="d.name + ' (' + d.mac.slice(-5) + ')'"></span>
                  <button type="button" class="chip" style="padding:3px 9px; font-size:11px; color:var(--green);" :disabled="busyBt"
                    @click="btAction(d.paired ? 'connect' : 'pair', d.mac)"
                    x-text="d.bound ? 'Connected ✓' : (d.paired ? 'Connect' : 'Pair')"></button>
                </div>
              </template>
            </div>
            <button type="button" class="btn b-red" style="width:100%; min-height:34px; padding:5px; margin-bottom:6px;" x-show="btInfo.bound_mac" :disabled="busyBt" @click="btAction('disconnect')">Disconnect Device</button>
            <div class="term-mini" x-text="btInfo.details"></div>
          </div>
        </template>
      </div>
      <!-- Wi-Fi Client Card -->
      <div class="card">
        <div class="card-title">
          <span>Wi-Fi · <strong :style="'color:' + (wifiInfo.active_ssid ? 'var(--green)' : 'var(--muted)')" x-text="wifiInfo.active_ssid || 'Idle'"></strong></span>
          <button type="button" class="chip" style="padding:3px 10px; font-size:11px;" @click="wifiAction('scan')" :disabled="busyWifi" x-text="busyWifiScan ? 'Scanning...' : '🔍 Scan'"></button>
        </div>

        <div class="list-scroll" x-show="wifiInfo.networks && wifiInfo.networks.length">
          <template x-for="w in wifiInfo.networks" :key="w.ssid">
            <div class="list-item">
              <div style="min-width:0; flex:1;">
                <div style="font-weight:600; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                  <span x-text="w.ssid"></span>
                  <span x-show="w.saved" style="font-size:10px; color:var(--sky); margin-left:4px;">★</span>
                </div>
                <div style="font-size:10.5px; color:var(--muted);" x-text="w.signal + '% · ' + w.security"></div>
              </div>
              <button type="button" class="chip"
                :style="'padding:3px 9px; font-size:11px; color:' + (w.connected ? 'var(--red)' : 'var(--green)')"
                :disabled="busyWifi"
                @click="w.connected ? wifiAction('disconnect', w.ssid) : requestWifiConnect(w)"
                x-text="w.connected ? 'Disconnect' : (w.saved ? 'Join' : 'Connect')"></button>
            </div>
          </template>
        </div>

        <div x-show="wifiTarget" style="background:var(--surface2); border:1px solid var(--border-hi); border-radius:11px; padding:9px; margin-bottom:8px;">
          <div style="font-size:12px; font-weight:700; margin-bottom:6px; color:var(--sky);" x-text="'Password for ' + (wifiTarget ? wifiTarget.ssid : '')"></div>
          <div class="row" style="margin-bottom:6px;">
            <input :type="wifiShowPass ? 'text' : 'password'" x-model="wifiPass" @keydown.enter="submitWifiPassword()" placeholder="Wi-Fi Password" style="padding:7px 10px; font-size:13px;">
            <button type="button" class="chip" @click="wifiShowPass = !wifiShowPass" x-text="wifiShowPass ? 'Hide' : 'Show'"></button>
          </div>
          <div class="row">
            <button type="button" class="btn b-gray" style="min-height:34px; padding:5px;" @click="wifiTarget = null; wifiPass = ''">Cancel</button>
            <button type="button" class="btn b-green" style="min-height:34px; padding:5px;" :disabled="busyWifi" @click="submitWifiPassword()" x-text="busyWifi ? 'Joining...' : 'Join'"></button>
          </div>
        </div>

        <div x-show="wifiInfo.saved && wifiInfo.saved.length" style="margin-bottom:8px;">
          <div style="font-size:10.5px; font-weight:700; text-transform:uppercase; color:var(--muted); margin-bottom:4px;">Saved Networks</div>
          <div class="list-scroll" style="max-height:95px; margin-bottom:0;">
            <template x-for="s in wifiInfo.saved" :key="s">
              <div class="list-item" style="padding:5px 8px;">
                <span style="font-weight:600; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; flex:1;" x-text="s"></span>
                <div style="display:flex; gap:4px; flex-shrink:0;">
                  <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px; color:var(--green);"
                    x-show="wifiInfo.active_ssid !== s" :disabled="busyWifi"
                    @click="requestWifiConnect({ ssid: s, saved: true, security: 'Saved' })">Connect</button>
                  <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px; color:var(--red);"
                    :disabled="busyWifi" @click="wifiAction('forget', s)">Forget</button>
                </div>
              </div>
            </template>
          </div>
        </div>

        <div class="term-mini" x-text="wifiInfo.details"></div>
      </div>

      <!-- GPS Card -->
      <div class="card">
        <div class="card-title">
          <span>GPS · <strong :style="'color:' + (gpsInfo.has_fix ? 'var(--green)' : 'var(--amber)')" x-text="gpsInfo.state"></strong></span>
          <a x-show="gpsInfo.maps_url" :href="gpsInfo.maps_url" target="_blank" class="chip"
            style="padding:3px 10px; font-size:11px; text-decoration:none; color:var(--green);">Open Map ↗</a>
        </div>
        <div class="switch-row">
          <div>
            <span class="switch-lbl" x-text="gpsEnabled ? 'Modem GNSS Enabled' : 'Modem GNSS Disabled'"></span>
            <span class="switch-sub">Hardware NMEA / 3GPP location</span>
          </div>
          <label class="switch">
            <input type="checkbox" :checked="gpsEnabled" :disabled="busyGps"
              @change="gpsEnabled = $event.target.checked; gpsAction($event.target.checked ? 'enable' : 'disable')">
            <span class="slider"></span>
          </label>
        </div>
        <div class="row" style="margin-bottom:8px;">
          <button type="button" class="btn"
            :style="phoneGpsWatch ? 'background:var(--green);color:#032219;' : 'background:var(--blue);color:#fff;'"
            @click="togglePhoneGps()"
            x-text="phoneGpsWatch ? '● Streaming Phone' : '📍 Stream Phone'">📍 Stream Phone</button>
          <button type="button" class="btn b-gray" style="flex:0.65;" :disabled="busyGps"
            x-show="gpsEnabled || phoneGpsWatch || gpsInfo.has_fix" @click="gpsAction('get')">Locate</button>
        </div>
        <div class="term-mini" x-text="gpsInfo.details"></div>
      </div>

    </div>
  </div>
</div>

<!-- General Confirm Modal -->
<div class="modal-backdrop" x-show="modal.open" x-cloak @click.self="closeModal()">
  <div class="modal-card">
    <div class="modal-icon" x-text="modal.icon"></div>
    <div class="modal-title" x-text="modal.title"></div>
    <div class="modal-body" x-text="modal.body"></div>
    <div class="modal-actions">
      <button type="button" class="btn b-gray" style="flex:1;" x-show="modal.cancelText" @click="closeModal()" x-text="modal.cancelText"></button>
      <button type="button" class="btn" style="flex:1;" :class="modal.altClass" x-show="modal.altText" @click="altModal()" x-text="modal.altText"></button>
      <button type="button" class="btn" style="flex:1;" :class="modal.confirmClass" @click="confirmModal()" x-text="modal.confirmText"></button>
    </div>
  </div>
</div>

<!-- Wi-Fi Hotspot Warning Modal -->
<div class="modal-backdrop" x-show="confirmWifi" x-cloak @click.self="confirmWifi = null">
  <div class="modal-card">
    <div class="modal-icon">⚠️</div>
    <div class="modal-title" style="color:var(--amber);">Hotspot Will Turn Off</div>
    <div class="modal-body">
      Connecting to <strong style="color:var(--text);" x-text="confirmWifi?.ssid"></strong> uses the same Wi-Fi radio and will disable the <strong style="color:var(--text);">hotspot</strong>. If you are connected over Wi-Fi, you will lose connection until you access the stick via USB (<code style="color:var(--sky);">192.168.68.1</code>).
    </div>
    <div class="modal-actions">
      <button type="button" class="btn b-gray" style="flex:1;" @click="confirmWifi = null">Cancel</button>
      <button type="button" class="btn b-amber" style="flex:1;" @click="proceedWifiConnect()">Connect Anyway</button>
    </div>
  </div>
</div>

<!-- Toasts -->
<div class="toast-wrap">
  <template x-for="t in toasts" :key="t.id">
    <div class="toast" :class="t.tone" x-text="t.msg"></div>
  </template>
</div>

<!-- Mobile Bottom Navigation -->
<nav class="bottom-nav">
  <button type="button" :class="tab==='ussd' && 'active'" @click="tab='ussd'">
    <span class="ico">⌗</span><span>USSD</span>
  </button>
  <button type="button" :class="tab==='sms' && 'active'" @click="tab='sms'">
    <span class="ico">✉</span><span>SMS</span>
  </button>
  <button type="button" :class="tab==='hw' && 'active'" @click="tab='hw'; fetchUsb('status')">
    <span class="ico">⚙</span><span>Hardware</span>
  </button>
</nav>
<script>
function modemApp() {
  return {
    theme: localStorage.getItem('openstick_theme') || 'dark',
    tab: 'ussd',
    status: {
      operator: 'Connecting...', tech: '--', signal: 0, mode: 'Auto',
      rf: '--', cell: '--', power: '--', temp: '--', sys: '--', hotspot_active: false,
      ip: '--'
    },
    usbInfo: { mode: 'checking...', is_host: false, details: 'Loading USB status...' },
    btInfo: { powered: false, bound_mac: '', devices: [], details: 'Bluetooth is OFF.' },
    wifiInfo: { active_ssid: '', networks: [], saved: [], details: 'Tap Scan to find Wi-Fi networks.' },
    wifiTarget: null, wifiPass: '', wifiShowPass: false, confirmWifi: null,
    gpsEnabled: false,
    phoneGpsWatch: null,
    gpsInfo: { state: 'idle', has_fix: false, maps_url: '', details: 'Enable Modem GNSS or tap Stream Phone.' },
    busyMode: false, busyHotspot: false, busyUsb: false, busyBt: false, busyBtScan: false,
    busyWifi: false, busyWifiScan: false, busyGps: false, busyReboot: false,
    ussdCode: '', ussdOutput: 'Ready. Tap a quick code or dial USSD.', ussdState: 'idle', ussdError: false, busyUssd: false,
    smsNumber: '1000', smsText: '', smsList: [], activeThread: null, smsNotice: '', smsOk: true, busySms: false,
    pollTimer: null,
    toasts: [],
    modal: {
      open: false, title: '', body: '', icon: '⚡', tone: 'info',
      confirmText: 'Confirm', cancelText: 'Cancel', confirmClass: 'b-blue', onConfirm: null,
      altText: '', altClass: 'b-red-solid', onAlt: null
    },

    toggleTheme() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem('openstick_theme', this.theme);
      document.documentElement.setAttribute('data-theme', this.theme);
    },

    toast(msg, tone = 'info') {
      const id = Date.now() + Math.random();
      this.toasts.push({ id, msg, tone });
      setTimeout(() => { this.toasts = this.toasts.filter(t => t.id !== id); }, 3800);
    },

    openModal({ title, body, icon = '⚡', tone = 'info', confirmText = 'Confirm', cancelText = 'Cancel', confirmClass = 'b-blue', onConfirm = null, altText = '', altClass = 'b-red-solid', onAlt = null }) {
      this.modal = { open: true, title, body, icon, tone, confirmText, cancelText, confirmClass, onConfirm, altText, altClass, onAlt };
    },

    askConfirm(opts) {
      this.openModal({ icon: '⚠️', tone: 'warn', confirmClass: 'b-amber', ...opts });
    },

    async altModal() {
      const fn = this.modal.onAlt;
      this.modal.open = false;
      if (fn) await fn();
    },

    closeModal() {
      this.modal.open = false;
      this.confirmWifi = null;
    },

    async confirmModal() {
      const fn = this.modal.onConfirm;
      this.modal.open = false;
      if (fn) await fn();
    },

    get smsThreads() {
      const sorted = [...this.smsList].sort((a, b) => {
        const ta = Date.parse(a.time || '') || 0;
        const tb = Date.parse(b.time || '') || 0;
        if (tb !== ta) return tb - ta;
        return (Number(b.id) || 0) - (Number(a.id) || 0);
      });
      const map = new Map();
      for (const m of sorted) {
        const key = (m.number || 'Unknown').trim();
        if (!map.has(key)) {
          map.set(key, {
            sender: key,
            latestText: m.text || '',
            latestTime: m.time || '',
            latestState: m.state || '',
            count: 1
          });
        } else {
          map.get(key).count++;
        }
      }
      return Array.from(map.values());
    },

    get activeMessages() {
      if (!this.activeThread) return [];
      return this.smsList
        .filter(m => (m.number || 'Unknown').trim() === this.activeThread)
        .sort((a, b) => {
          const ta = Date.parse(a.time || '') || 0;
          const tb = Date.parse(b.time || '') || 0;
          if (tb !== ta) return tb - ta;
          return (Number(b.id) || 0) - (Number(a.id) || 0);
        });
    },

    openThread(sender) {
      this.activeThread = sender;
      this.smsNumber = sender;
    },

    async init() {
      document.documentElement.setAttribute('data-theme', this.theme);
      await Promise.all([this.loadStatus(), this.loadSms(), this.fetchUsb('status'), this.btAction('status'), this.wifiAction('status'), this.gpsAction('get')]);
      setInterval(() => this.loadStatus(), 10000);
      setInterval(() => this.loadSms(true), 8000);
      setInterval(() => { if (this.phoneGpsWatch || this.gpsInfo.has_fix) this.gpsAction('get'); }, 5000);
    },

    async loadStatus() {
      try {
        const r = await fetch('/api/status');
        if (r.ok) this.status = await r.json();
      } catch (e) {}
    },

    async fetchUsb(action) {
      this.busyUsb = true;
      try {
        const r = await fetch('/api/usb', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ action })
        });
        if (r.ok) {
          this.usbInfo = await r.json();
          if (action !== 'status') this.toast('USB mode switched to ' + this.usbInfo.mode, 'ok');
        }
      } catch (e) {
        this.usbInfo.details = 'Error querying USB mode (if switched to host, USB ethernet drops—connect via Wi-Fi).';
        this.toast('USB network changed—connect via Wi-Fi if usb0 dropped.', 'err');
      } finally {
        this.busyUsb = false;
      }
    },

    setUsbMode(target) {
      if (target === 'host') {
        this.openModal({
          title: 'Switch to USB Host Mode?',
          body: 'USB Ethernet (usb0) will disconnect immediately so the port can power external USB devices (like RTL-SDR). Make sure Wi-Fi hotspot or client access is active first.',
          icon: '🔌', tone: 'warn', confirmText: 'Switch to Host', cancelText: 'Cancel', confirmClass: 'b-blue',
          onConfirm: () => this.fetchUsb('host')
        });
        return;
      }
      this.fetchUsb(target);
    },

    async btAction(action, mac = '') {
      this.busyBt = true;
      if (action === 'scan') this.busyBtScan = true;
      try {
        const r = await fetch('/api/bt', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ action, mac })
        });
        if (r.ok) {
          this.btInfo = await r.json();
          if (action === 'on') this.toast('Bluetooth enabled', 'ok');
          else if (action === 'off') this.toast('Bluetooth disabled', 'info');
          else if (action === 'scan') this.toast('Bluetooth scan complete', 'info');
          else if (action === 'pair' || action === 'connect') {
            this.toast('Connected to ' + mac, 'ok');
            await this.gpsAction('get');
          }
        }
      } catch (e) {
        this.btInfo.details = 'Bluetooth request failed: ' + e;
      } finally {
        this.busyBt = false;
        this.busyBtScan = false;
      }
    },

    requestWifiConnect(net) {
      if (net.saved || net.security === 'Open' || net.security === '--') {
        if (this.status.hotspot_active) {
          this.confirmWifi = { ssid: net.ssid, password: '' };
        } else {
          this.wifiAction('connect', net.ssid, '');
        }
      } else {
        this.wifiTarget = net;
        this.wifiPass = '';
        this.wifiShowPass = false;
      }
    },

    submitWifiPassword() {
      if (!this.wifiTarget) return;
      const payload = { ssid: this.wifiTarget.ssid, password: this.wifiPass };
      this.wifiTarget = null;
      this.wifiPass = '';
      if (this.status.hotspot_active) {
        this.confirmWifi = payload;
      } else {
        this.wifiAction('connect', payload.ssid, payload.password);
      }
    },

    async proceedWifiConnect() {
      if (!this.confirmWifi) return;
      const { ssid, password } = this.confirmWifi;
      this.confirmWifi = null;
      await this.wifiAction('connect', ssid, password);
    },

    async wifiAction(action, ssid = '', password = '') {
      this.busyWifi = true;
      if (action === 'scan') this.busyWifiScan = true;
      try {
        const r = await fetch('/api/wifi', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ action, ssid, password })
        });
        if (r.ok) {
          const d = await r.json();
          if (!d.ok && d.error) {
            this.toast(d.error, 'err');
          } else {
            this.wifiInfo = d;
            if (action === 'scan') this.toast('Wi-Fi scan complete', 'info');
            else if (action === 'connect') {
              this.toast('Connected to ' + ssid, 'ok');
              await this.loadStatus();
            } else if (action === 'disconnect') {
              this.toast('Disconnected from ' + ssid, 'info');
              await this.loadStatus();
            } else if (action === 'forget') {
              this.toast('Forgot ' + ssid, 'info');
            }
          }
        }
      } catch (e) {
        this.wifiInfo.details = 'Connection interrupted (hotspot likely dropped—reconnect via USB 192.168.68.1).';
      } finally {
        this.busyWifi = false;
        this.busyWifiScan = false;
      }
    },

    togglePhoneGps() {
      if (this.phoneGpsWatch !== null) {
        clearInterval(this.phoneGpsWatch);
        this.phoneGpsWatch = null;
        this.toast('Stopped streaming phone GPS', 'info');
        return;
      }
      if (!navigator.geolocation) {
        this.toast('Geolocation not supported by browser', 'err');
        return;
      }
      let inFlight = false;
      const pushOnce = () => {
        if (inFlight) return;
        inFlight = true;
        navigator.geolocation.getCurrentPosition(
          async (pos) => {
            try {
              const { latitude: lat, longitude: lon, accuracy: acc, speed } = pos.coords;
              await fetch('/api/gps_push', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ lat, lon, acc, speed })
              });
              await this.gpsAction('get');
            } catch (e) {} finally { inFlight = false; }
          },
          (err) => {
            inFlight = false;
            if (err.code === 3) { this.gpsInfo.details = 'Waiting for phone location fix...'; return; }
            this.gpsInfo.details = 'Phone GPS error (' + err.message + ').';
            this.toast('GPS error: ' + err.message, 'err');
            if (this.phoneGpsWatch !== null) { clearInterval(this.phoneGpsWatch); this.phoneGpsWatch = null; }
          },
          { enableHighAccuracy: false, maximumAge: 5000, timeout: 10000 }
        );
      };
      this.toast('Streaming phone GPS every 5s...', 'ok');
      pushOnce();
      this.phoneGpsWatch = setInterval(pushOnce, 5000);
    },

    async gpsAction(action) {
      if (this.busyGps) return;
      this.busyGps = true;
      try {
        const r = await fetch('/api/gps', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ action })
        });
        if (r.ok) {
          this.gpsInfo = await r.json();
          if (action === 'enable') this.gpsEnabled = true;
          else if (action === 'disable') this.gpsEnabled = false;
          else if (this.gpsInfo.state && this.gpsInfo.state !== 'idle' && this.gpsInfo.state !== 'disabled' && this.gpsInfo.state !== 'error') {
            this.gpsEnabled = true;
          }
        }
      } catch (e) {
        if (action !== 'get') {
          this.gpsInfo.details = 'GPS request interrupted (check connection and retry).';
        }
      } finally {
        this.busyGps = false;
      }
    },


    async sendPower(action) {
      this.busyReboot = true;
      try {
        await fetch('/api/power', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ action })
        });
        const isOff = action === 'poweroff';
        this.openModal({
          title: isOff ? 'Shutting Down...' : 'Rebooting Device...',
          body: isOff
            ? 'Power-off command sent. Wait ~10 seconds for LEDs to turn off before unplugging power.'
            : 'Reboot command sent. Wait ~30 seconds, then refresh this page once Wi-Fi or USB reconnects.',
          icon: isOff ? '⏻' : '↻', tone: isOff ? 'danger' : 'info',
          confirmText: 'Got It', cancelText: '', confirmClass: 'b-green'
        });
      } catch (e) {}
    },

    rebootDevice() {
      this.openModal({
        title: 'Device Power Options',
        body: 'Choose whether to restart the OpenStick (~30s) or shut it down completely so you can safely unplug power.',
        icon: '⏻', tone: 'danger', cancelText: 'Cancel',
        altText: 'Power Off', altClass: 'b-red-solid', onAlt: () => this.sendPower('poweroff'),
        confirmText: 'Reboot', confirmClass: 'b-amber', onConfirm: () => this.sendPower('reboot')
      });
    },

    async toggleHotspot() {
      this.busyHotspot = true;
      try {
        const r = await fetch('/api/hotspot', { method: 'POST' });
        const d = await r.json();
        if (!d.ok && d.error) {
          this.openModal({ title: 'Hotspot Error', body: d.error, icon: '⚠', tone: 'danger', confirmText: 'Dismiss', cancelText: '', confirmClass: 'b-gray' });
        } else {
          this.toast('Wi-Fi Hotspot updated', 'ok');
        }
        await this.loadStatus();
      } finally { this.busyHotspot = false; }
    },

    async toggleMode() {
      this.busyMode = true;
      try {
        await fetch('/api/mode', { method: 'POST' });
        this.toast('Switching network mode...', 'info');
        setTimeout(() => this.loadStatus(), 2000);
      } finally { this.busyMode = false; }
    },
    clearUssd() { this.ussdOutput = 'Cleared. Ready.'; this.ussdError = false; },
    quickUssd(code) { this.ussdCode = code; this.sendUssd('dial'); },

    async sendUssd(mode) {
      const code = this.ussdCode.trim();
      if (!code) return;
      this.busyUssd = true; this.ussdError = false; this.ussdOutput = 'Sending ' + code + '...';
      try {
        const r = await fetch('/api/ussd', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ code, mode })
        });
        const d = await r.json();
        this.ussdOutput = d.output || '(Empty response)';
        this.ussdState = d.state || 'idle';
        this.ussdError = !!d.error;
        this.ussdCode = '';
      } catch (e) {
        this.ussdError = true; this.ussdOutput = 'Network error: ' + e;
      } finally { this.busyUssd = false; }
    },

    async cancelUssd() {
      const r = await fetch('/api/ussd_cancel', { method: 'POST' });
      const d = await r.json();
      this.ussdOutput = d.output; this.ussdState = 'idle'; this.ussdError = false;
      this.toast('USSD session ended', 'info');
    },

    async loadSms(silent = false) {
      try {
        const r = await fetch('/api/sms');
        if (r.ok) {
          const list = await r.json();
          const prevRx = this.smsList.filter(m => m.state !== 'sent').length;
          const newRx = list.filter(m => m.state !== 'sent').length;
          this.smsList = list;
          if (this.pollTimer && newRx > prevRx) {
            clearInterval(this.pollTimer);
            this.pollTimer = null;
            this.smsOk = true;
            this.smsNotice = 'Reply received';
            setTimeout(() => { if (this.smsNotice === 'Reply received') this.smsNotice = ''; }, 3000);
          }
        }
      } catch (e) { if (!silent) this.smsNotice = 'Failed to read SMS'; }
    },

    async sendSms() {
      const number = this.smsNumber.trim();
      const text = this.smsText.trim();
      if (!number || !text) return;
      this.busySms = true; this.smsNotice = 'Sending to ' + number + '...';
      try {
        const r = await fetch('/api/sms_send', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ number, text })
        });
        const d = await r.json();
        this.smsOk = d.ok;
        this.smsNotice = d.message + (d.ok ? ' · Watching for reply...' : '');
        if (d.ok) {
          this.smsText = '';
          await this.loadSms(true);
          let checks = 0;
          clearInterval(this.pollTimer);
          this.pollTimer = setInterval(() => {
            checks++;
            this.loadSms(true);
            if (checks >= 6) {
              clearInterval(this.pollTimer);
              this.pollTimer = null;
              if (this.smsNotice.includes('Watching')) this.smsNotice = '';
            }
          }, 3000);
        }
      } finally { this.busySms = false; }
    },


    async delSms(id) {
      await fetch('/api/sms_del', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ id })
      });
      this.loadSms(true);
      this.toast('Message deleted', 'info');
    },

    clearAllSms() {
      this.openModal({
        title: 'Delete All Messages?',
        body: 'This will permanently delete all ' + this.smsList.length + ' stored SMS messages from the modem and SIM card.',
        icon: '🗑', tone: 'danger', confirmText: 'Delete All', cancelText: 'Keep Messages', confirmClass: 'b-red-solid',
        onConfirm: async () => {
          await fetch('/api/sms_clear', { method: 'POST' });
          this.activeThread = null;
          this.loadSms(true);
          this.toast('All SMS messages cleared', 'ok');
        }
      });
    }
  };
}
</script>
</body>
</html>
"""
def run_cmd(cmd, timeout=25):
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except subprocess.TimeoutExpired:
        return -1, "", "Timed out waiting for modem/network."
    except Exception as e:
        return -1, "", str(e)


def handle_usb_mode(action):
    if action not in ("host", "gadget", "status"):
        action = "status"

    if action in ("host", "gadget"):
        run_cmd(["/usr/local/bin/usb-mode", action], timeout=10)

    _, st_out, st_err = run_cmd(["/usr/local/bin/usb-mode", "status"], timeout=5)
    raw_status = (st_out or st_err or "unknown").strip()

    m = re.search(r"Current USB Mode:\s*(\S+)", raw_status, re.I)
    role = m.group(1).lower() if m else "unknown"
    is_host = (role == "host")
    mode_label = role.upper()

    lines = [f"Current USB Mode: {role}"]
    if is_host:
        rc_u, ls_out, _ = run_cmd(["lsusb"], timeout=5)
        devs = [l for l in ls_out.splitlines() if "root hub" not in l.lower()] if rc_u == 0 else []
        lines.append("Connected USB Devices:")
        lines.extend(devs if devs else ["  (No external USB devices detected)"])
        _, cards_out, _ = run_cmd(["cat", "/proc/asound/cards"], timeout=3)
        if cards_out:
            lines.append("ALSA Sound Cards:")
            lines.extend("  " + c for c in cards_out.splitlines() if "Loopback" not in c)
    else:
        lines.append("Gadget mode active (USB RNDIS/ADB available, battery charging enabled).")

    return {
        "mode": mode_label,
        "is_host": is_host,
        "details": "\n".join(lines)
    }


PHONE_GPS = {"lat": None, "lon": None, "acc": None, "speed": None, "ts": 0}


def handle_gps_push(data):
    try:
        lat = float(data.get("lat"))
        lon = float(data.get("lon"))
        acc = data.get("acc") or data.get("accuracy")
        spd = data.get("speed")
        PHONE_GPS.update({
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "acc": round(float(acc), 1) if acc is not None else None,
            "speed": round(float(spd) * 3.6, 1) if spd is not None else None,
            "ts": time.time()
        })
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def handle_bt(action, mac="", channel=1):
    if action == "on":
        run_cmd(["hciconfig", "hci0", "up"], timeout=5)
        run_cmd(["btmgmt", "power", "off"], timeout=4)
        run_cmd(["btmgmt", "public-addr", "00:1A:7D:DA:71:13"], timeout=4)
        run_cmd(["btmgmt", "power", "on"], timeout=4)
        run_cmd(["btmgmt", "connectable", "on"], timeout=4)
        run_cmd(["btmgmt", "bondable", "on"], timeout=4)
        run_cmd(["btmgmt", "discov", "on"], timeout=4)
        run_cmd(["btmgmt", "advertising", "on"], timeout=4)
    elif action == "off":
        run_cmd(["rfcomm", "release", "all"], timeout=4)
        run_cmd(["bluetoothctl", "discoverable", "off"], timeout=4)
        run_cmd(["bluetoothctl", "power", "off"], timeout=4)
        run_cmd(["btmgmt", "power", "off"], timeout=4)
        run_cmd(["hciconfig", "hci0", "down"], timeout=4)
    elif action == "scan":
        run_cmd(["btmgmt", "find"], timeout=12)
    elif action == "pair" and mac:
        run_cmd(["bluetoothctl", "agent", "NoInputNoOutput"], timeout=4)
        run_cmd(["bluetoothctl", "pair", mac], timeout=12)
        run_cmd(["bluetoothctl", "trust", mac], timeout=5)
        _, out, _ = run_cmd(["sdptool", "browse", mac], timeout=8)
        m = re.search(r"(?:Serial|SPP|GPS|NMEA).*?Channel:\s*(\d+)", out, re.I | re.S)
        ch = int(m.group(1)) if m else int(channel or 1)
        run_cmd(["rfcomm", "release", "0"], timeout=3)
        run_cmd(["rfcomm", "bind", "0", mac, str(ch)], timeout=5)
    elif action == "connect" and mac:
        run_cmd(["rfcomm", "release", "0"], timeout=3)
        run_cmd(["rfcomm", "bind", "0", mac, str(int(channel or 1))], timeout=5)
    elif action == "disconnect":
        run_cmd(["rfcomm", "release", "all"], timeout=4)

    _, show_out, show_err = run_cmd(["bluetoothctl", "show"], timeout=4)
    powered = "Powered: yes" in (show_out + show_err)

    devices = []
    _, dev_out, _ = run_cmd(["bluetoothctl", "devices"], timeout=4)
    _, paired_out, _ = run_cmd(["bluetoothctl", "devices", "Paired"], timeout=4)
    paired_set = set(re.findall(r"Device\s+([0-9A-F:]{17})", paired_out))
    _, rf_out, _ = run_cmd(["rfcomm", "-a"], timeout=4)
    bm = re.search(r"rfcomm0:\s*([0-9A-F:]{17})", rf_out)
    bound_mac = bm.group(1) if bm else ""

    for line in dev_out.splitlines():
        dm = re.match(r"Device\s+([0-9A-F:]{17})\s+(.*)", line.strip())
        if dm:
            dmac, dname = dm.group(1), dm.group(2).strip()
            devices.append({"mac": dmac, "name": dname or dmac, "paired": dmac in paired_set, "bound": dmac == bound_mac})

    details = f"Adapter: {'ON' if powered else 'OFF'}"
    if bound_mac:
        details += f" · Connected {bound_mac}"
    elif powered:
        details += " · Ready for devices."
    return {"powered": powered, "bound_mac": bound_mac, "devices": devices, "details": details}

def handle_wifi(action, ssid="", password=""):
    if action == "connect" and ssid:
        _, pre_act, _ = run_cmd(["nmcli", "-t", "-f", "NAME", "connection", "show", "--active"], timeout=4)
        was_hotspot = "hotspot" in pre_act.splitlines()
        if was_hotspot:
            run_cmd(["nmcli", "connection", "down", "hotspot"], timeout=6)

        if password:
            run_cmd(["nmcli", "connection", "delete", ssid], timeout=5)
            cmd = ["nmcli", "dev", "wifi", "connect", ssid, "password", password]
        else:
            _, profs, _ = run_cmd(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show"], timeout=4)
            is_saved = any(line == f"{ssid}:802-11-wireless" for line in profs.splitlines())
            cmd = ["nmcli", "connection", "up", ssid] if is_saved else ["nmcli", "dev", "wifi", "connect", ssid]

        rc, out, err = run_cmd(cmd, timeout=22)
        if rc != 0:
            if password:
                run_cmd(["nmcli", "connection", "delete", ssid], timeout=5)
            if was_hotspot:
                run_cmd(["nmcli", "connection", "up", "hotspot"], timeout=8)
            return {"ok": False, "error": err or out or "Failed to connect"}

    elif action == "disconnect" and ssid:
        run_cmd(["nmcli", "connection", "down", ssid], timeout=8)

    elif action == "forget" and ssid:
        run_cmd(["nmcli", "connection", "delete", ssid], timeout=6)

    active_ssid = ""
    _, act_out, _ = run_cmd(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show", "--active"], timeout=4)
    for line in act_out.splitlines():
        if line.endswith(":802-11-wireless"):
            name = line.rsplit(":", 1)[0].replace(r"\:", ":")
            if name != "hotspot":
                active_ssid = name
                break

    saved = []
    _, sav_out, _ = run_cmd(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show"], timeout=4)
    for line in sav_out.splitlines():
        if line.endswith(":802-11-wireless"):
            name = line.rsplit(":", 1)[0].replace(r"\:", ":")
            if name and name != "hotspot" and name not in saved:
                saved.append(name)

    rescan = "yes" if action == "scan" else "auto"
    _, out, _ = run_cmd(
        ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan", rescan],
        timeout=15
    )

    nets = []
    seen = set()
    for line in out.splitlines():
        parts = line.rsplit(":", 3)
        if len(parts) == 4:
            in_use, net_ssid, sig, sec = parts
            net_ssid = net_ssid.replace(r"\:", ":").strip()
            if net_ssid and net_ssid not in seen:
                seen.add(net_ssid)
                nets.append({
                    "ssid": net_ssid,
                    "signal": int(sig) if sig.isdigit() else 0,
                    "security": sec or "Open",
                    "saved": net_ssid in saved,
                    "connected": (in_use.strip() == "*") or (net_ssid == active_ssid)
                })

    nets.sort(key=lambda x: (not x["connected"], not x["saved"], -x["signal"]))
    details = f"Connected to {active_ssid}" if active_ssid else "Not connected to external Wi-Fi."
    return {
        "ok": True,
        "active_ssid": active_ssid,
        "networks": nets,
        "saved": saved,
        "details": details
    }


def handle_gps(action):
    if action == "get" and PHONE_GPS["lat"] is not None and (time.time() - PHONE_GPS["ts"]) < 60:
        lat, lon = PHONE_GPS["lat"], PHONE_GPS["lon"]
        age = int(time.time() - PHONE_GPS["ts"])
        acc_s = f" · ±{PHONE_GPS['acc']}m" if PHONE_GPS["acc"] is not None else ""
        spd_s = f" · {PHONE_GPS['speed']} km/h" if PHONE_GPS["speed"] is not None else ""
        return {
            "state": f"Phone GPS ({age}s ago)",
            "has_fix": True,
            "maps_url": f"https://google.com{lat},{lon}",
            "details": f"Lat: {lat}, Lon: {lon}{acc_s}{spd_s}\nSource: Wi-Fi HTTP stream (/api/gps_push)"
        }
    enable_note = ""
    if action == "disable":
        rc, out, err = run_cmd([
            "mmcli", "-m", "any",
            "--location-disable-gps-nmea",
            "--location-disable-gps-raw"
        ], timeout=10)
        return {
            "state": "DISABLED",
            "has_fix": False,
            "maps_url": "",
            "details": (out or err or "GPS disabled. Cellular RF released.").strip()
        }
    if action == "enable":
        rc, out, err = run_cmd([
            "mmcli", "-m", "any",
            "--location-enable-gps-nmea",
            "--location-enable-gps-raw",
            "--location-enable-3gpp"
        ], timeout=10)
        run_cmd(["mmcli", "-m", "any", "--location-set-gps-refresh-rate=1"], timeout=5)
        enable_note = (out or err or "GPS enabled.").strip()

    rc, out, err = run_cmd(["mmcli", "-m", "any", "--location-get", "-J"], timeout=12)
    if rc != 0 or not out:
        return {
            "state": "error",
            "has_fix": False,
            "maps_url": "",
            "details": (enable_note + "\n" + (err or "Could not query GPS")).strip()
        }

    try:
        loc = json.loads(out).get("modem", {}).get("location", {})
        gps = loc.get("gps", {})
        lat = gps.get("latitude", "--")
        lon = gps.get("longitude", "--")
        alt = gps.get("altitude", "--")
        utc = gps.get("utc", "--")
        raw_nmea = gps.get("nmea", [])
        nmea_lines = raw_nmea if isinstance(raw_nmea, list) else str(raw_nmea).splitlines()

        sats = 0
        for line in nmea_lines:
            if line.startswith("$GPGSV"):
                parts = line.split(",")
                if len(parts) > 3 and parts[3].isdigit():
                    sats = max(sats, int(parts[3]))

        has_fix = bool(lat and lon and lat != "--" and lon != "--")
        maps_url = f"https://google.com{lat},{lon}" if has_fix else ""
        state = "FIX LOCKED" if has_fix else (f"SEARCHING ({sats} sats)" if nmea_lines else "DISABLED / IDLE")

        lines = []
        if enable_note:
            lines.append(enable_note)
        if has_fix:
            lines.append(f"Lat: {lat}  Lon: {lon}")
            lines.append(f"Alt: {alt} m · UTC: {utc} · Sats: {sats}")
        else:
            lines.append(f"No coordinate fix yet · Satellites visible: {sats}")
            if nmea_lines:
                first_nmea = "\n".join(nmea_lines[:3])
                lines.append(first_nmea)

        return {
            "state": state,
            "has_fix": has_fix,
            "maps_url": maps_url,
            "details": "\n".join(lines)
        }
    except Exception as e:
        return {"state": "parse error", "has_fix": False, "maps_url": "", "details": str(e)}


def get_ussd_status():
    rc, out, _ = run_cmd(["mmcli", "-m", "any", "--3gpp-ussd-status", "-J"], timeout=5)
    if rc == 0 and out:
        try:
            ussd = json.loads(out).get("modem", {}).get("3gpp", {}).get("ussd", {})
            st = ussd.get("status") or "idle"
            req = ussd.get("network-request") or ""
            notif = ussd.get("network-notification") or ""
            msg = req if req != "--" else (notif if notif != "--" else "")
            return st, msg
        except Exception:
            pass
    return "idle", ""


def handle_ussd(code, mode):
    is_full_code = code.startswith("*") and code.endswith("#")
    prev_status, prev_msg = get_ussd_status()

    if mode == "dial" or is_full_code:
        if prev_status not in ("idle", ""):
            run_cmd(["mmcli", "-m", "any", "--3gpp-ussd-cancel"], timeout=5)
            time.sleep(0.3)
            prev_status, prev_msg = get_ussd_status()
        rc, out, err = run_cmd(["mmcli", "-m", "any", f"--3gpp-ussd-initiate={code}"])
    else:
        rc, out, err = run_cmd(["mmcli", "-m", "any", f"--3gpp-ussd-respond={code}"])

    combined = (out + "\n" + err).strip()
    m = re.search(r"USSD session (?:initiated|responded).*?:\s*'([\s\S]*)'\s*$", combined)
    text = m.group(1).strip() if m else ""

    new_status, net_msg = get_ussd_status()
    if not text or "successfully" in text.lower():
        for _ in range(12):
            if net_msg and net_msg != "--" and net_msg != prev_msg:
                break
            if new_status == "idle" and net_msg and net_msg != "--" and net_msg != prev_msg:
                break
            time.sleep(0.4)
            new_status, net_msg = get_ussd_status()

    if text and "successfully" not in text.lower():
        pass
    elif net_msg and net_msg != "--" and net_msg != prev_msg:
        text = net_msg
    elif not text:
        text = combined

    is_err = ("terminated by network" in combined.lower() or "nonetwork" in combined.lower() or "error" in combined.lower()) and not text
    if "nonetwork" in combined.lower() and (not text or "nonetwork" in text.lower()):
        text = (
            "USSD failed: NoNetworkFound (4G LTE CSFB failed or GPS RF busy).\n"
            "Tip: Disable GPS if active, tap 'Net: 4G ⇄' in the top bar to switch to 3G, dial again, then switch back to 4G."
        )
    if "terminated by network" in combined.lower() and (not text or "terminated" in text.lower()):
        text = (
            "USSD terminated by network (common on 4G/LTE when CSFB fails).\n"
            "Tip: Tap 'Net' in the top bar to switch to 3G, try again, then switch back."
        )

    return {"output": text or "Session finished (no text).", "state": new_status, "error": is_err}


def get_sys_telemetry():
    v_str = ""
    vfile = "/sys/class/power_supply/pm8916-bms-vm/voltage_now"
    if os.path.exists(vfile):
        try:
            v_str = f"{int(open(vfile).read().strip()) / 1000000:.2f}V"
        except Exception:
            pass

    t_mod, t_pmic = "", ""
    tz_root = "/sys/class/thermal"
    if os.path.isdir(tz_root):
        for entry in sorted(os.listdir(tz_root)):
            tfile = os.path.join(tz_root, entry, "temp")
            typefile = os.path.join(tz_root, entry, "type")
            if os.path.exists(tfile):
                try:
                    raw = int(open(tfile).read().strip())
                    c = raw // 1000 if raw > 1000 else (raw // 10 if raw > 150 else raw)
                    ztype = open(typefile).read().strip() if os.path.exists(typefile) else entry
                    if 15 <= c <= 110:
                        if "pm8916" in ztype:
                            t_pmic = f"{c}°"
                        elif "modem" in ztype or not t_mod:
                            t_mod = f"{c}°C"
                except Exception:
                    pass
    temp = f"{t_pmic}/{t_mod}" if (t_pmic and t_mod) else (t_mod or (f"{t_pmic}C" if t_pmic else (v_str or "--")))

    power = f"{v_str} (USB)" if v_str else "USB Power"
    ps_dir = "/sys/class/power_supply"
    if os.path.isdir(ps_dir):
        for name in sorted(os.listdir(ps_dir)):
            cap_file = os.path.join(ps_dir, name, "capacity")
            st_file = os.path.join(ps_dir, name, "status")
            if os.path.exists(cap_file):
                try:
                    cap = open(cap_file).read().strip()
                    st = open(st_file).read().strip() if os.path.exists(st_file) else ""
                    usb_on = False
                    for p in os.listdir(ps_dir):
                        on_f = os.path.join(ps_dir, p, "online")
                        tp_f = os.path.join(ps_dir, p, "type")
                        if os.path.exists(on_f) and os.path.exists(tp_f):
                            if open(tp_f).read().strip() == "USB" and open(on_f).read().strip() == "1":
                                usb_on = True
                    if not usb_on and st == "Charging":
                        power = f"{cap}% {v_str} (No VBUS!)"
                    elif usb_on:
                        power = f"{cap}% {v_str} ⚡"
                    else:
                        power = f"{cap}% {v_str}"
                    break
                except Exception:
                    pass

    free_mb = 0
    try:
        mem = {}
        with open("/proc/meminfo") as f:
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    mem[parts[0].strip()] = int(parts[1].strip().split()[0])
        kb = mem.get("MemAvailable") or (mem.get("MemFree", 0) + mem.get("Cached", 0))
        free_mb = kb // 1024
    except Exception:
        pass

    hs_active = False
    hs_ssid = ""
    _, hs_out, _ = run_cmd(["nmcli", "-t", "-f", "NAME", "connection", "show", "--active"], timeout=4)
    if "hotspot" in [x.strip() for x in hs_out.splitlines()]:
        hs_active = True
        _, ssid_out, _ = run_cmd(["nmcli", "-g", "802-11-wireless.ssid", "connection", "show", "hotspot"], timeout=4)
        hs_ssid = ssid_out.strip() or "hotspot"

    clients = 0
    if hs_active:
        _, iw_out, _ = run_cmd(["iw", "dev", "wlan0", "station", "dump"], timeout=3)
        if "Station " in iw_out:
            clients = iw_out.count("Station ")
        else:
            try:
                with open("/proc/net/arp") as f:
                    clients = sum(1 for line in f if "wlan0" in line and "0x2" in line)
            except Exception:
                pass

    sys_str = f"{free_mb}MB ({clients})" if hs_active else f"{free_mb}MB"
    return power, temp, sys_str, hs_active


def get_modem_status():
    power, temp, sys_str, hs_active = get_sys_telemetry()

    _, ip_out, _ = run_cmd(["hostname", "-I"], timeout=3)
    ips = [x for x in ip_out.split() if not x.startswith("127.") and ":" not in x]
    lan_ips = [x for x in ips if x.startswith(("192.168.", "10.42."))]
    ip_addr = lan_ips[0] if lan_ips else (ips[0] if ips else "No IP")


    base = {
        "operator": "Modem Offline", "tech": "--", "signal": 0, "mode": "Auto",
        "rf": "--", "cell": "--", "power": power, "temp": temp, "sys": sys_str,
        "ip": ip_addr, "hotspot_active": hs_active
    }


    rc, out, _ = run_cmd(["mmcli", "-m", "any", "-J"], timeout=8)
    if rc != 0 or not out:
        return base

    try:
        m = json.loads(out).get("modem", {})
        gpp = m.get("3gpp", {})
        gen = m.get("generic", {})

        op_name = (gpp.get("operator-name") or "").strip()
        op_code = (gpp.get("operator-code") or "").strip().replace(" ", "")
        if op_name and op_name != "--":
            operator = f"{op_name} ({op_code})" if (op_code and op_code != "--" and op_code not in op_name) else op_name
        elif op_code and op_code != "--":
            operator = op_code
        else:
            operator = "Searching..."


        techs = gen.get("access-technologies", [])
        tech_str = "/".join(t.upper() for t in techs) if isinstance(techs, list) and techs else (str(techs).upper() if techs else "--")

        sig_obj = gen.get("signal-quality", {})
        sig_val = sig_obj.get("value", "0") if isinstance(sig_obj, dict) else str(sig_obj)
        sig = int(sig_val) if str(sig_val).isdigit() else 0

        modes_raw = str(gen.get("current-modes", ""))
        if "preferred: 3g" in modes_raw or ("allowed: 3g" in modes_raw and "4g" not in modes_raw):
            mode_label = "3G"
        elif "preferred: 4g" in modes_raw or ("allowed: 4g" in modes_raw and "3g" not in modes_raw):
            mode_label = "4G"
        else:
            mode_label = "Auto"

        rf_str = f"{sig}%"
        rc_s, out_s, _ = run_cmd(["mmcli", "-m", "any", "--signal-get", "-J"], timeout=4)
        if rc_s == 0 and out_s:
            try:
                sig_data = json.loads(out_s).get("modem", {}).get("signal", {})
                lte = sig_data.get("lte", {})
                umts = sig_data.get("umts", {})
                rsrp = lte.get("rsrp") or umts.get("rscp")
                snr = lte.get("snr") or umts.get("ecio")
                if rsrp and rsrp != "--":
                    rf_str = f"{rsrp} dBm" + (f" · SNR {snr}" if snr and snr != "--" else "")
                else:
                    run_cmd(["mmcli", "-m", "any", "--signal-setup=5"], timeout=3)
            except Exception:
                pass


        cell_str = "--"
        rc_l, out_l, _ = run_cmd(["mmcli", "-m", "any", "--location-get", "-J"], timeout=4)
        if rc_l == 0 and out_l:
            try:
                loc = json.loads(out_l).get("modem", {}).get("location", {}).get("3gpp", {})
                cid = loc.get("cid", "")
                lac = loc.get("lac", "")
                if cid and cid != "--":
                    cell_str = f"CID {cid}" + (f" ({lac})" if lac and lac != "--" else "")
            except Exception:
                pass

        base.update({
            "operator": operator, "tech": tech_str, "signal": sig,
            "mode": mode_label, "rf": rf_str, "cell": cell_str
        })
        return base
    except Exception:
        return base


def toggle_network_mode():
    st = get_modem_status()
    if st["mode"] == "3G":
        run_cmd(["mmcli", "-m", "any", "--set-allowed-modes=4g", "--set-preferred-mode=none"], timeout=8)
        return {"mode": "4G"}
    else:
        run_cmd(["mmcli", "-m", "any", "--set-allowed-modes=3g", "--set-preferred-mode=none"], timeout=8)
        return {"mode": "3G"}


def toggle_hotspot():
    _, _, _, active = get_sys_telemetry()
    cmd = ["nmcli", "connection", "down" if active else "up", "hotspot"]
    rc, out, err = run_cmd(cmd, timeout=15)
    return {"ok": rc == 0, "error": err or out}


def get_all_sms():
    rc, out, _ = run_cmd(["mmcli", "-m", "any", "--messaging-list-sms", "-J"], timeout=8)
    if rc != 0 or not out:
        return []
    try:
        paths = json.loads(out).get("modem.messaging.sms", [])
    except Exception:
        paths = re.findall(r"/SMS/\d+", out)

    ids = [p.split("/")[-1] for p in paths if p.split("/")[-1].isdigit()]
    msgs = []
    for sid in reversed(ids[-25:]):
        rc, raw, _ = run_cmd(["mmcli", "-s", sid, "-J"], timeout=5)
        if rc == 0 and raw:
            try:
                s = json.loads(raw).get("sms", {})
                c = s.get("content", {})
                p = s.get("properties", {})
                ts = p.get("timestamp", "").replace("T", " ")[:16]
                msgs.append({
                    "id": sid,
                    "number": c.get("number", "Unknown"),
                    "text": c.get("text", ""),
                    "state": p.get("state", ""),
                    "time": ts
                })
            except Exception:
                continue
    return msgs


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_bytes(self, data, ctype, code=200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, obj, code=200):
        self.send_bytes(json.dumps(obj).encode("utf-8"), "application/json", code)

    def do_GET(self):
        if self.path == "/":
            self.send_bytes(HTML_PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif self.path == "/alpine.min.js":
            js_path = os.path.join(BASE_DIR, "alpine.min.js")
            if os.path.exists(js_path):
                with open(js_path, "rb") as f:
                    self.send_bytes(f.read(), "application/javascript; charset=utf-8")
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path == "/api/status":
            self.send_json(get_modem_status())
        elif self.path == "/api/sms":
            self.send_json(get_all_sms())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        data = json.loads(raw) if raw else {}

        if self.path == "/api/usb":
            self.send_json(handle_usb_mode(data.get("action", "status")))
        elif self.path == "/api/bt":
            self.send_json(handle_bt(data.get("action", "status"), data.get("mac", ""), data.get("channel", 1)))
        elif self.path == "/api/wifi":
            self.send_json(handle_wifi(
                data.get("action", "status"),
                data.get("ssid", "").strip(),
                data.get("password", "")
            ))
        elif self.path == "/api/gps_push":
            self.send_json(handle_gps_push(data))
        elif self.path == "/api/gps":
            self.send_json(handle_gps(data.get("action", "get")))
        elif self.path == "/api/power":
            act = data.get("action", "reboot")
            if act not in ("reboot", "poweroff"):
                act = "reboot"
            self.send_json({"ok": True, "action": act})
            threading.Timer(0.6, lambda: subprocess.run(["systemctl", act])).start()
        elif self.path == "/api/ussd":
            self.send_json(handle_ussd(data.get("code", "").strip(), data.get("mode", "auto")))
        elif self.path == "/api/ussd_cancel":
            _, out, err = run_cmd(["mmcli", "-m", "any", "--3gpp-ussd-cancel"], timeout=5)
            self.send_json({"output": out or err or "Session cancelled."})
        elif self.path == "/api/hotspot":
            self.send_json(toggle_hotspot())
        elif self.path == "/api/mode":
            self.send_json(toggle_network_mode())
        elif self.path == "/api/sms_send":
            num = re.sub(r'["\n\r]', '', data.get("number", "").strip())
            txt = re.sub(r'["\n\r]', ' ', data.get("text", "").strip())
            rc, create, err = run_cmd(["mmcli", "-m", "any", f'--messaging-create-sms=text="{txt}",number="{num}"'])
            m = re.search(r"/SMS/(\d+)", create)
            if m:
                rc2, out2, err2 = run_cmd(["mmcli", "-s", m.group(1), "--send"])
                self.send_json({"ok": rc2 == 0, "message": out2 or err2 or "Sent"})
            else:
                self.send_json({"ok": False, "message": err or create or "Failed to create SMS"})
        elif self.path == "/api/sms_del":
            sid = str(data.get("id", ""))
            if sid.isdigit():
                run_cmd(["mmcli", "-m", "any", f"--messaging-delete-sms={sid}"])
            self.send_json({"ok": True})
        elif self.path == "/api/sms_clear":
            for m in get_all_sms():
                run_cmd(["mmcli", "-m", "any", f"--messaging-delete-sms={m['id']}"], timeout=4)
            self.send_json({"ok": True})
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8088), Handler)
    print("OpenStick UI running on http://0.0.0.0:8088")
    server.serve_forever()


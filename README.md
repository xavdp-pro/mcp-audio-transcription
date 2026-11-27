# 🎙️ MCP Audio Transcription

**Serveur MCP pour transcription audio avec Faster-Whisper**

## 📋 Description

Serveur MCP permettant la transcription audio en temps réel avec support de 11 langues et 5 modèles Whisper.

## 🎯 Fonctionnalités

- ✅ Transcription audio multilingue (11 langues)
- ✅ 5 modèles Whisper (tiny, base, small, medium, large)
- ✅ Détection automatique de langue
- ✅ API wrapper pour Voxtral/Faster-Whisper
- ✅ Support formats audio standards
- ✅ Async avec aiohttp

## 🌍 Langues Supportées

```
🇫🇷 Français (fr)      🇬🇧 Anglais (en)       🇪🇸 Espagnol (es)
🇩🇪 Allemand (de)      🇮🇹 Italien (it)       🇵🇹 Portugais (pt)
🇸🇦 Arabe (ar)         🇨🇳 Chinois (zh)       🇯🇵 Japonais (ja)
🇰🇷 Coréen (ko)        🇷🇺 Russe (ru)
```

## 🛠️ Installation

### Prérequis

```bash
# Service Voxtral doit être actif sur port 8001
# Ou Faster-Whisper installé localement
pip install faster-whisper
```

### Variables d'environnement

```bash
VOXTRAL_API_URL=http://localhost:8624
```

## 🚀 Utilisation

### Démarrer le serveur

```bash
python audio_transcription_server.py
```

### Outils disponibles

1. **transcribe_audio**
   - Transcrire un fichier audio
   - Paramètres : file_path, language, model

2. **detect_audio_language**
   - Détecter la langue automatiquement
   - Paramètre : file_path

3. **get_service_info**
   - Obtenir infos sur le service Voxtral

4. **check_service_health**
   - Vérifier l'état du service

5. **list_supported_languages**
   - Liste des 11 langues supportées

6. **list_available_models**
   - Liste des 5 modèles Whisper

## 📊 Modèles Whisper

| Modèle | Taille | Précision | Vitesse |
|--------|--------|-----------|---------|
| tiny | 39M | ⭐⭐☆☆☆ | ⚡⚡⚡⚡⚡ |
| base | 74M | ⭐⭐⭐☆☆ | ⚡⚡⚡⚡☆ |
| small | 244M | ⭐⭐⭐⭐☆ | ⚡⚡⚡☆☆ |
| medium | 769M | ⭐⭐⭐⭐⭐ | ⚡⚡☆☆☆ |
| large | 1.5B | ⭐⭐⭐⭐⭐ | ⚡☆☆☆☆ |

## 💡 Cas d'Usage

- 📝 Transcription de réunions
- 🎬 Sous-titrage vidéos
- 📞 Transcription d'appels
- 🎓 Transcription cours/conférences
- ♿ Accessibilité

## 🔧 Configuration

Le serveur se connecte à Voxtral (port 8001) ou utilise Faster-Whisper local.

## 📚 Documentation Complète

Voir la documentation principale : `/apps/aj6/app/docs/mcp/MCP_AUDIO_TRANSCRIPTION_IMPLEMENTATION.md`

---

**Version :** 1.0.0  
**Date :** Novembre 2025  
**License :** Propriétaire

---

## Support

If you find this project useful and would like to support its development, you can buy me a coffee:

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/xavdp)

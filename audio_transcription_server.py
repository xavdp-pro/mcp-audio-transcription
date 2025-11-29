#!/usr/bin/env python3
"""
MCP Server for Audio Transcription
Wrapper for Voxtral/Faster-Whisper service
"""

import asyncio
import json
import logging
import requests
import aiohttp
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

# MCP SDK (using same pattern as document_generator_server.py)
try:
    from mcp.server import Server
    from mcp.types import Tool, TextContent
except ImportError:
    # Fallback for testing without MCP SDK
    logging.warning("MCP SDK not available, running in standalone mode")
    Server = None
    Tool = None
    TextContent = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("audio-transcription-mcp")

# Initialize MCP server
if Server:
    app = Server("audio-transcription")
else:
    app = None

# Voxtral API configuration (AJ7 port)
VOXTRAL_API_URL = "http://localhost:8624"
DEFAULT_LANGUAGE = "fr"
SUPPORTED_LANGUAGES = ["fr", "en", "es", "de", "it", "pt", "ar", "zh", "ja", "ko", "ru"]
AVAILABLE_MODELS = ["tiny", "base", "small", "medium", "large"]


# ============================================================================
# Audio Transcription Functions
# ============================================================================

async def transcribe_audio_file(
    file_path: str,
    language: str = DEFAULT_LANGUAGE,
    model: str = "base"
) -> Dict[str, Any]:
    """
    Transcribe an audio file using Voxtral/Faster-Whisper

    Args:
        file_path: Path to audio file
        language: Language code (fr, en, etc.)
        model: Whisper model to use

    Returns:
        Dict with transcription result
    """
    try:
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}"
            }

        # Prepare multipart form data
        async with aiohttp.ClientSession() as session:
            data = aiohttp.FormData()
            data.add_field('file',
                          open(file_path, 'rb'),
                          filename=file_path_obj.name,
                          content_type='audio/wav')
            data.add_field('language', language)

            # Call Voxtral API
            async with session.post(
                f"{VOXTRAL_API_URL}/transcribe",
                data=data,
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                result = await response.json()

                if result.get("success"):
                    return {
                        "success": True,
                        "transcription": result["transcription"],
                        "language": result["language"],
                        "duration": result["duration"],
                        "file": file_path
                    }
                else:
                    return {
                        "success": False,
                        "error": result.get("error", "Unknown error")
                    }

    except aiohttp.ClientError as e:
        logger.error(f"Voxtral API connection error: {e}")
        return {
            "success": False,
            "error": f"Cannot connect to Voxtral service at {VOXTRAL_API_URL}. Make sure it's running."
        }
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


def transcribe_audio_file_sync(
    file_path: str,
    language: str = DEFAULT_LANGUAGE
) -> Dict[str, Any]:
    """
    Synchronous version using requests (for compatibility)
    """
    try:
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}"
            }

        # Prepare multipart form data
        with open(file_path, 'rb') as audio_file:
            files = {'file': (file_path_obj.name, audio_file, 'audio/wav')}
            data = {'language': language}

            # Call Voxtral API
            response = requests.post(
                f"{VOXTRAL_API_URL}/transcribe",
                files=files,
                data=data,
                timeout=120
            )

            result = response.json()

            if result.get("success"):
                return {
                    "success": True,
                    "transcription": result["transcription"],
                    "language": result["language"],
                    "duration": result["duration"],
                    "file": file_path
                }
            else:
                return {
                    "success": False,
                    "error": result.get("error", "Unknown error")
                }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": f"Cannot connect to Voxtral service at {VOXTRAL_API_URL}. Make sure it's running on port 8624."
        }
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


def detect_language(file_path: str) -> Dict[str, Any]:
    """
    Detect language of audio file
    """
    # Transcribe with language auto-detection
    result = transcribe_audio_file_sync(file_path, language="auto")

    if result.get("success"):
        return {
            "success": True,
            "detected_language": result["language"],
            "file": file_path
        }
    else:
        return result


def get_service_info() -> Dict[str, Any]:
    """
    Get Voxtral service information
    """
    try:
        response = requests.get(f"{VOXTRAL_API_URL}/api/info", timeout=5)
        if response.status_code == 200:
            info = response.json()
            return {
                "success": True,
                "service": info.get("service", "Voxtral"),
                "model": info.get("model", "base"),
                "status": info.get("status", "unknown"),
                "languages": info.get("languages", SUPPORTED_LANGUAGES),
                "url": VOXTRAL_API_URL
            }
        else:
            return {
                "success": False,
                "error": f"Service returned status {response.status_code}"
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"Service not available: {str(e)}",
            "url": VOXTRAL_API_URL
        }


def check_service_health() -> Dict[str, Any]:
    """
    Check if Voxtral service is running and healthy
    """
    try:
        response = requests.get(f"{VOXTRAL_API_URL}/api/info", timeout=3)
        return {
            "success": True,
            "status": "healthy" if response.status_code == 200 else "degraded",
            "url": VOXTRAL_API_URL
        }
    except Exception as e:
        return {
            "success": False,
            "status": "down",
            "error": str(e),
            "url": VOXTRAL_API_URL,
            "help": "Start Voxtral service: cd /apps/aj6/app/voxtral && python api_faster_whisper.py"
        }


def get_supported_languages() -> List[str]:
    """
    Get list of supported languages
    """
    return SUPPORTED_LANGUAGES


def get_available_models() -> List[str]:
    """
    Get list of available Whisper models
    """
    return AVAILABLE_MODELS


# ============================================================================
# MCP Tool Definitions
# ============================================================================

if Tool:
    TOOLS = [
        Tool(
            name="transcribe_audio",
            description="Transcribe an audio file to text using Faster-Whisper. Supports multiple languages.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Absolute path to the audio file (wav, mp3, webm, etc.)"
                    },
                    "language": {
                        "type": "string",
                        "description": f"Language code (default: {DEFAULT_LANGUAGE}). Supported: {', '.join(SUPPORTED_LANGUAGES)}",
                        "default": DEFAULT_LANGUAGE
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="detect_audio_language",
            description="Automatically detect the language spoken in an audio file",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Absolute path to the audio file"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="get_service_info",
            description="Get information about the Voxtral transcription service (status, model, capabilities)",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="check_service_health",
            description="Check if the Voxtral transcription service is running and healthy",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="list_supported_languages",
            description="Get list of all supported languages for transcription",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="list_available_models",
            description="Get list of available Whisper models (tiny, base, small, medium, large)",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]
else:
    TOOLS = []


# ============================================================================
# MCP Server Handlers
# ============================================================================

if app:
    @app.list_tools()
    async def list_tools() -> List[Tool]:
        """List available tools"""
        return TOOLS

    @app.call_tool()
    async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle tool calls"""
        try:
            if name == "transcribe_audio":
                file_path = arguments["file_path"]
                language = arguments.get("language", DEFAULT_LANGUAGE)

                result = await transcribe_audio_file(file_path, language)

                if result["success"]:
                    response = f"""✅ Transcription réussie !

📄 Fichier: {result['file']}
🗣️ Langue détectée: {result['language']}
⏱️ Durée: {result['duration']}s

📝 Transcription:
{result['transcription']}
"""
                else:
                    response = f"❌ Erreur de transcription: {result['error']}"

                return [TextContent(type="text", text=response)]

            elif name == "detect_audio_language":
                file_path = arguments["file_path"]
                result = detect_language(file_path)

                if result["success"]:
                    response = f"✅ Langue détectée: {result['detected_language']}"
                else:
                    response = f"❌ Erreur: {result['error']}"

                return [TextContent(type="text", text=response)]

            elif name == "get_service_info":
                result = get_service_info()

                if result["success"]:
                    response = f"""📊 Informations Service Voxtral

Service: {result['service']}
Modèle: {result['model']}
Status: {result['status']}
URL: {result['url']}
Langues supportées: {', '.join(result['languages'])}
"""
                else:
                    response = f"❌ Service non disponible: {result['error']}"

                return [TextContent(type="text", text=response)]

            elif name == "check_service_health":
                result = check_service_health()

                if result["success"]:
                    response = f"✅ Service Voxtral: {result['status']} ({result['url']})"
                else:
                    response = f"""❌ Service Voxtral DOWN

URL: {result['url']}
Erreur: {result['error']}

{result.get('help', '')}
"""

                return [TextContent(type="text", text=response)]

            elif name == "list_supported_languages":
                languages = get_supported_languages()
                response = f"🌍 Langues supportées ({len(languages)}):\n" + "\n".join([f"  - {lang}" for lang in languages])
                return [TextContent(type="text", text=response)]

            elif name == "list_available_models":
                models = get_available_models()
                response = f"🤖 Modèles Whisper disponibles:\n" + "\n".join([f"  - {model}" for model in models])
                return [TextContent(type="text", text=response)]

            else:
                return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]

        except Exception as e:
            logger.error(f"Error calling tool {name}: {e}")
            return [TextContent(type="text", text=f"❌ Error: {str(e)}")]


# ============================================================================
# Standalone Mode (for testing)
# ============================================================================

async def main():
    """Run MCP server"""
    if not app:
        logger.error("MCP SDK not available. Install with: pip install mcp")
        return

    logger.info("🎙️ Audio Transcription MCP Server starting...")
    logger.info(f"📍 Voxtral API: {VOXTRAL_API_URL}")

    # Check service health
    health = check_service_health()
    if health["success"]:
        logger.info(f"✅ Voxtral service: {health['status']}")
    else:
        logger.warning(f"⚠️ Voxtral service: {health['status']}")
        logger.warning(f"   {health.get('help', '')}")

    # Start server
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

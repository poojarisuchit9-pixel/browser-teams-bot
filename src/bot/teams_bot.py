"""
Microsoft Teams Bot
Handles browser automation for logging into Teams and joining meetings
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from pathlib import Path
import time

logger = logging.getLogger(__name__)


class TeamsBot:
    """Automates Microsoft Teams login and meeting participation"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Teams Bot

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.is_in_meeting = False
        self.meeting_start_time = None

    async def initialize(self):
        """Initialize Playwright browser"""
        logger.info("Initializing browser...")

        self.playwright = await async_playwright().start()

        # Browser configuration
        browser_config = self.config.get('browser', {})
        headless = browser_config.get('headless', False)

        # Launch browser with specific options for Teams
        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--use-fake-ui-for-media-stream',  # Auto-allow camera/mic
                '--use-fake-device-for-media-stream',  # Use fake media devices
                '--disable-blink-features=AutomationControlled',  # Hide automation
                '--no-sandbox',
                '--disable-dev-shm-usage',
            ]
        )

        # Create context with permissions
        self.context = await self.browser.new_context(
            viewport=browser_config.get('viewport', {'width': 1920, 'height': 1080}),
            user_agent=browser_config.get('user_agent',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'),
            permissions=['microphone', 'camera', 'notifications']
        )

        # Create page
        self.page = await self.context.new_page()

        # Set timeout
        self.page.set_default_timeout(browser_config.get('timeout', 30000))

        logger.info("Browser initialized successfully")

    async def login(self, email: str, password: str) -> bool:
        """
        Login to Microsoft Teams

        Args:
            email: Teams email address
            password: Teams password

        Returns:
            True if login successful
        """
        try:
            logger.info(f"Logging in to Teams with email: {email}")

            # Navigate to Teams
            teams_url = self.config.get('teams', {}).get('login_url', 'https://teams.microsoft.com')
            await self.page.goto(teams_url)

            # Wait for and enter email
            await self.page.wait_for_selector('input[type="email"]', timeout=10000)
            await self.page.fill('input[type="email"]', email)
            await self.page.click('input[type="submit"]')

            await asyncio.sleep(2)

            # Wait for and enter password
            await self.page.wait_for_selector('input[type="password"]', timeout=10000)
            await self.page.fill('input[type="password"]', password)
            await self.page.click('input[type="submit"]')

            logger.info("Credentials entered, waiting for MFA or redirect...")

            # Handle MFA if needed
            await self._handle_mfa()

            # Handle "Stay signed in?" prompt
            await self._handle_stay_signed_in()

            # Wait for Teams to load
            await self._wait_for_teams_load()

            logger.info("Successfully logged in to Teams")
            return True

        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    async def _handle_mfa(self):
        """Handle Multi-Factor Authentication if required"""
        try:
            # Check if MFA is required (common selectors)
            mfa_selectors = [
                'input[name="otc"]',  # One-time code
                'div[data-value="PhoneAppNotification"]',  # Authenticator app
                'div[data-value="PhoneAppOTP"]',  # Authenticator code
                'div[data-value="OneWaySMS"]',  # SMS code
            ]

            for selector in mfa_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        logger.warning("MFA detected! Please complete MFA manually...")
                        logger.warning("You have 60 seconds to complete MFA")

                        # Wait for user to complete MFA
                        await asyncio.sleep(60)
                        return
                except:
                    continue

        except Exception as e:
            logger.debug(f"No MFA required or MFA check failed: {e}")

    async def _handle_stay_signed_in(self):
        """Handle 'Stay signed in?' dialog"""
        try:
            # Look for "Yes" button on "Stay signed in?" dialog
            yes_button = await self.page.wait_for_selector(
                'input[type="submit"][value="Yes"]',
                timeout=5000
            )
            if yes_button:
                await yes_button.click()
                logger.info("Clicked 'Stay signed in'")
        except:
            logger.debug("No 'Stay signed in' prompt found")

    async def _wait_for_teams_load(self):
        """Wait for Teams to fully load"""
        try:
            # Wait for Teams app to load (multiple possible indicators)
            await self.page.wait_for_selector(
                'button[aria-label*="Call"], div[role="main"], .app-bar',
                timeout=30000
            )
            logger.info("Teams interface loaded")
            await asyncio.sleep(3)
        except Exception as e:
            logger.warning(f"Couldn't confirm Teams loaded: {e}")

    async def join_meeting(self, meeting_link: str) -> bool:
        """
        Join a Teams meeting

        Args:
            meeting_link: Teams meeting URL

        Returns:
            True if successfully joined
        """
        try:
            logger.info(f"Joining meeting: {meeting_link}")

            # Navigate to meeting link
            await self.page.goto(meeting_link)
            await asyncio.sleep(3)

            # Click "Join now" or "Join on the web instead"
            try:
                web_button = await self.page.wait_for_selector(
                    'a:has-text("Join on the web instead"), a:has-text("Continue on this browser")',
                    timeout=5000
                )
                if web_button:
                    await web_button.click()
                    logger.info("Clicked 'Join on the web'")
                    await asyncio.sleep(2)
            except:
                logger.debug("Already in web view")

            # Turn off camera and microphone
            await self._configure_media_devices()

            # Enter display name if required
            await self._enter_display_name()

            # Click "Join now" button
            await self._click_join_button()

            # Wait to confirm we're in the meeting
            await self._wait_for_meeting_join()

            self.is_in_meeting = True
            self.meeting_start_time = time.time()

            logger.info("Successfully joined the meeting")
            return True

        except Exception as e:
            logger.error(f"Failed to join meeting: {e}")
            return False

    async def _configure_media_devices(self):
        """Configure camera and microphone settings"""
        try:
            # Turn off camera
            camera_toggle = await self.page.query_selector(
                'button[aria-label*="Camera"], toggle-button[data-tid="toggle-video"]'
            )
            if camera_toggle:
                is_on = await camera_toggle.get_attribute('aria-pressed')
                if is_on == 'true':
                    await camera_toggle.click()
                    logger.info("Camera turned off")

            # Microphone - keep it on for speaking
            mic_toggle = await self.page.query_selector(
                'button[aria-label*="Microphone"], toggle-button[data-tid="toggle-mute"]'
            )
            if mic_toggle:
                is_muted = await mic_toggle.get_attribute('aria-pressed')
                if is_muted == 'true':
                    await mic_toggle.click()
                    logger.info("Microphone turned on")

            await asyncio.sleep(1)

        except Exception as e:
            logger.warning(f"Could not configure media devices: {e}")

    async def _enter_display_name(self):
        """Enter bot display name"""
        try:
            name_input = await self.page.wait_for_selector(
                'input[placeholder*="name"], input[aria-label*="name"]',
                timeout=3000
            )
            if name_input:
                bot_name = self.config.get('teams', {}).get('bot_display_name', 'Interview Assistant')
                await name_input.fill(bot_name)
                logger.info(f"Entered display name: {bot_name}")
        except:
            logger.debug("No name input field found")

    async def _click_join_button(self):
        """Click the Join Now button"""
        join_selectors = [
            'button:has-text("Join now")',
            'button[data-tid="prejoin-join-button"]',
            'button:has-text("Join")',
            'button[aria-label*="Join"]'
        ]

        for selector in join_selectors:
            try:
                join_button = await self.page.wait_for_selector(selector, timeout=3000)
                if join_button:
                    await join_button.click()
                    logger.info("Clicked 'Join now' button")
                    await asyncio.sleep(3)
                    return
            except:
                continue

        logger.warning("Could not find 'Join now' button")

    async def _wait_for_meeting_join(self):
        """Wait for confirmation that we've joined the meeting"""
        try:
            # Look for meeting controls or participant list
            await self.page.wait_for_selector(
                'button[aria-label*="Leave"], button[data-tid="call-hangup"], div[role="list"]',
                timeout=15000
            )
            logger.info("Confirmed presence in meeting")
            await asyncio.sleep(2)
        except Exception as e:
            logger.warning(f"Couldn't confirm meeting join: {e}")

    async def send_message(self, message: str):
        """
        Send a text message in the Teams chat

        Args:
            message: Message to send
        """
        try:
            # Open chat panel
            chat_button = await self.page.query_selector(
                'button[aria-label*="Chat"], button[data-tid="chat-button"]'
            )
            if chat_button:
                await chat_button.click()
                await asyncio.sleep(1)

            # Find message input
            message_input = await self.page.wait_for_selector(
                'div[role="textbox"], textarea[aria-label*="message"]',
                timeout=5000
            )

            if message_input:
                # Type the message with realistic delay
                await message_input.fill(message)
                await asyncio.sleep(0.5)

                # Send the message
                send_button = await self.page.query_selector(
                    'button[aria-label*="Send"], button[data-tid="send-message-button"]'
                )
                if send_button:
                    await send_button.click()
                    logger.info(f"Sent message: {message[:50]}...")
                else:
                    # Try pressing Enter
                    await message_input.press('Enter')
                    logger.info(f"Sent message (Enter): {message[:50]}...")

        except Exception as e:
            logger.error(f"Failed to send message: {e}")

    async def get_participants(self) -> list:
        """
        Get list of current meeting participants

        Returns:
            List of participant names
        """
        try:
            # Open participants panel
            participants_button = await self.page.query_selector(
                'button[aria-label*="People"], button[data-tid="people-button"]'
            )
            if participants_button:
                await participants_button.click()
                await asyncio.sleep(1)

            # Get participant names
            participant_elements = await self.page.query_selector_all(
                'div[role="listitem"] span, li[role="listitem"] span'
            )

            participants = []
            for elem in participant_elements[:20]:  # Limit to first 20
                name = await elem.text_content()
                if name and name.strip():
                    participants.append(name.strip())

            logger.info(f"Found {len(participants)} participants")
            return participants

        except Exception as e:
            logger.error(f"Failed to get participants: {e}")
            return []

    async def leave_meeting(self):
        """Leave the current meeting"""
        try:
            logger.info("Leaving meeting...")

            # Find and click the Leave/Hang up button
            leave_selectors = [
                'button[aria-label*="Leave"]',
                'button[data-tid="call-hangup"]',
                'button:has-text("Leave")',
                'button[aria-label*="Hang up"]'
            ]

            for selector in leave_selectors:
                try:
                    leave_button = await self.page.wait_for_selector(selector, timeout=3000)
                    if leave_button:
                        await leave_button.click()
                        logger.info("Clicked 'Leave' button")
                        await asyncio.sleep(2)
                        self.is_in_meeting = False
                        return
                except:
                    continue

            logger.warning("Could not find 'Leave' button")

        except Exception as e:
            logger.error(f"Failed to leave meeting: {e}")

    async def screenshot(self, filename: str):
        """
        Take a screenshot

        Args:
            filename: Path to save screenshot
        """
        try:
            await self.page.screenshot(path=filename)
            logger.info(f"Screenshot saved: {filename}")
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")

    async def close(self):
        """Close browser and cleanup"""
        try:
            if self.is_in_meeting:
                await self.leave_meeting()

            if self.page:
                await self.page.close()

            if self.context:
                await self.context.close()

            if self.browser:
                await self.browser.close()

            if self.playwright:
                await self.playwright.stop()

            logger.info("Browser closed successfully")

        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

    def get_meeting_duration(self) -> Optional[float]:
        """
        Get current meeting duration in seconds

        Returns:
            Meeting duration in seconds, or None if not in meeting
        """
        if self.is_in_meeting and self.meeting_start_time:
            return time.time() - self.meeting_start_time
        return None

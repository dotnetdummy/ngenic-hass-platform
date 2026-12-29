"""Config flow component for Ngenic integration."""

from collections.abc import Mapping
import logging
from typing import Any

from ngenicpy import AsyncNgenic
from ngenicpy.exceptions import ClientException
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_TOKEN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_AUTO_TUNE,
    CONF_LOWEST_SETPOINT,
    DEFAULT_AUTO_TUNE,
    DEFAULT_LOWEST_SETPOINT,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


@callback
def configured_instances(hass: HomeAssistant) -> set:
    """Return a set of configured Ngenic instances."""

    return {
        entry.data[CONF_TOKEN] for entry in hass.config_entries.async_entries(DOMAIN)
    }


async def _async_validate_token(token: str) -> tuple[str | None, str | None]:
    """Validate an API token and return (tune_name, error)."""
    try:
        async with AsyncNgenic(token=token) as ngenic:
            tune_name = None
            for tune in await ngenic.async_tunes():
                tune_name = tune["tuneName"]
    except ClientException:
        return None, "bad_token"

    if tune_name is None:
        return None, "no_tunes"

    return tune_name, None


@config_entries.HANDLERS.register(DOMAIN)
class FlowHandler(config_entries.ConfigFlow):
    """Handle a config flow for Ngenic integration."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "OptionsFlowHandler":
        """Return the options flow handler."""
        return OptionsFlowHandler()

    def _show_form(self, step_id: str = "user", error: str | None = None):
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TOKEN): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    )
                }
            ),
            errors={"base": error} if error is not None else {},
            description_placeholders={
                "developer_portal_url": "https://developer.ngenic.se/"
            },
        )

    async def async_step_import(self, import_config: dict[str, str]):
        """Import a config entry from configuration.yaml."""
        return await self.async_step_user(import_config)

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Handle the start of the config flow."""

        if user_input is not None:
            token = user_input[CONF_TOKEN]
            if token in configured_instances(self.hass):
                return self._show_form("user", "already_configured")

            tune_name, error = await _async_validate_token(token)
            if error is not None:
                return self._show_form("user", error)

            return self.async_create_entry(title=tune_name, data=user_input)

        return self._show_form("user")

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ):
        """Handle reconfiguration of the API token."""
        reconfigure_entry = self._get_reconfigure_entry()

        if user_input is not None:
            token = user_input[CONF_TOKEN]
            if (
                token != reconfigure_entry.data.get(CONF_TOKEN)
                and token in configured_instances(self.hass)
            ):
                return self._show_form("reconfigure", "already_configured")

            _, error = await _async_validate_token(token)
            if error is not None:
                return self._show_form("reconfigure", error)

            return self.async_update_reload_and_abort(
                reconfigure_entry,
                data_updates={CONF_TOKEN: token},
            )

        return self._show_form("reconfigure")

    async def async_step_reauth(self, entry_data: Mapping[str, Any]):
        """Handle reauthentication when the API token is rejected."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ):
        """Confirm reauthentication with a new API token."""
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            token = user_input[CONF_TOKEN]
            if (
                token != reauth_entry.data.get(CONF_TOKEN)
                and token in configured_instances(self.hass)
            ):
                return self._show_form("reauth_confirm", "already_configured")

            _, error = await _async_validate_token(token)
            if error is not None:
                return self._show_form("reauth_confirm", error)

            return self.async_update_reload_and_abort(
                reauth_entry,
                data_updates={CONF_TOKEN: token},
            )

        return self._show_form("reauth_confirm")


class OptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Ngenic integration."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        """Manage Ngenic away mode default options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current_auto_tune = self.config_entry.options.get(
            CONF_AUTO_TUNE, DEFAULT_AUTO_TUNE
        )
        current_lowest_setpoint = self.config_entry.options.get(
            CONF_LOWEST_SETPOINT, DEFAULT_LOWEST_SETPOINT
        )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_AUTO_TUNE, default=current_auto_tune): bool,
                    vol.Required(
                        CONF_LOWEST_SETPOINT, default=current_lowest_setpoint
                    ): vol.All(vol.Coerce(float), vol.Range(min=5.0, max=30.0)),
                }
            ),
        )

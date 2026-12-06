import aiosqlite
import discord

from events.event_data import EventData


class EventView(discord.ui.View):
    def __init__(self, event: EventData, db) -> None:
        super().__init__(timeout=None)
        self.event = event
        self.db = db

    async def refresh(self, interaction: discord.Interaction) -> None:
        try:
            await interaction.response.edit_message(
                embed=self.event.to_embed(),
                view=self,
            )
    
        except discord.HTTPException:
            message = (
                "Ton action a bien été enregistrée, mais je n'ai pas pu "
                "actualiser le message Discord."
            )
    
            if interaction.response.is_done():
                await interaction.followup.send(message, ephemeral=True)
            else:
                await interaction.response.send_message(
                    message,
                    ephemeral=True,
                )

    @discord.ui.button(
        label="Participer",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="event:join",
    )
    async def participer(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:

        user_id = interaction.user.id

        if user_id in self.event.participants:
            await interaction.response.send_message(
                "Tu participes déjà à cet événement !",
                ephemeral=True,
            )
            return

        # Enregistrement dans SQLite.
        try:
            await self.db.add_participant(self.event.id, user_id)
        except aiosqlite.Error:
            await interaction.response.send_message(
                "Impossible d'enregistrer ta participation. Réessaie plus tard.",
                ephemeral=True,
            )
            return

        # Mise à jour de la liste en mémoire.
        self.event.participants.append(user_id)

        await self.refresh(interaction)

    @discord.ui.button(
        label="Se retirer",
        style=discord.ButtonStyle.danger,
        emoji="➖",
        custom_id="event:leave",
    )
    async def se_retirer(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:

        user_id = interaction.user.id

        if user_id not in self.event.participants:
            await interaction.response.send_message(
                "Tu ne participes pas à cet événement.",
                ephemeral=True,
            )
            return

        # Suppression dans SQLite.
        try:
            await self.db.remove_participant(self.event.id, user_id)
        except aiosqlite.Error:
            await interaction.response.send_message(
                "Impossible d'enregistrer ton retrait. Réessaie plus tard.",
                ephemeral=True,
            )
            return

        # Mise à jour de la liste en mémoire.
        self.event.participants.remove(user_id)

        await self.refresh(interaction)
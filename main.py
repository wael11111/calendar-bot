import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from events.event_commands import Event
from events.database import Database
from events.event_manager import event_manager
from events.event_view import EventView


load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")


class EventBot(commands.Bot):
    async def setup_hook(self) -> None:
        self.db = Database()
        await self.db.connect()
        print("Connexion à SQLite réussie.")

        # Restauration des événements depuis SQLite.
        events_restaures = await event_manager.restore(self.db)
        print(f"{len(events_restaures)} événement(s) restauré(s).")

        # Réactivation des boutons sur les anciens messages Discord.
        for event in events_restaures:
            if event.message_id is not None:
                self.add_view(
                    EventView(event, self.db),
                    message_id=event.message_id,
                )

        print("Vues persistantes enregistrées.")

        await self.tree.sync()
        print("Commandes slash synchronisées.")

    async def close(self) -> None:
        # Ferme la connexion à la base de données.
        if hasattr(self, "db"):
            await self.db.close()
            print("Connexion SQLite fermée.")

        await super().close()

intents = discord.Intents.default()
bot = EventBot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user} (ID : {bot.user.id})")


bot.tree.add_command(Event(bot))


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError(
            "Le token Discord est introuvable. Vérifie le fichier .env et la variable DISCORD_TOKEN."
        )
    bot.run(TOKEN)

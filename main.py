import os


# Import the main discord.py library
import discord

# Import the commands extension, which provides Bot functionality
from discord.ext import commands

from google import genai

from groq import Groq


from openai import OpenAI

groq = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

openrouter = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1"
)

gemini = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)



# Create a custom bot class that inherits from commands.Bot
class Client(commands.Bot):

    # Runs automatically when the bot successfully logs in
    async def on_ready(self):

        # Sync slash commands to the specified guild (server)
        synced = await self.tree.sync()

        # Print how many slash commands were synced
        print(f"Synced {len(synced)} command(s)")

        # Print the bot's username
        print(f'We have logged in as {self.user}')

    # Runs every time a message is sent in a channel the bot can see
    async def on_message(self, message):

        # Prevent the bot from responding to itself
        if message.author == self.user:
            return

        # Check if the message starts with "hello"
        if message.content.startswith('hello'):

            # Send a greeting back to the user
            await message.channel.send(
                f'hello, {message.author}!'
            )

    # Runs when someone adds a reaction to a message
    async def on_reaction_add(self, reaction, user):

        # Ignore reactions from bots
        if user.bot:
            return

        # Send a message showing who reacted and what emoji they used
        await reaction.message.channel.send(
            f'{user} reacted with {reaction.emoji} to the message: {reaction.message.content}'
        )


# Create default intents (permissions/events the bot can receive)
intents = discord.Intents.default()

# Enable reading message content
# Without this, the bot cannot see what users type
intents.message_content = True


# Create the bot instance
client = Client(

    # Prefix for traditional commands like !ping
    command_prefix='!',

    # Give the bot the intents we configured above
    intents=intents
)



# Create a slash command named /hello
@client.tree.command(

    # Command name users will type
    name="hello",

    # Description shown in Discord
    description="Say hello to the bot"
)
async def hello(interaction: discord.Interaction):

    # Respond when the command is used
    await interaction.response.send_message(
        f'Hello, {interaction.user}! I am SealGPT! Nice to meet you!'
    )


# Create a slash command named /confession
@client.tree.command(

    # Command name
    name="confession",

    # Description shown in Discord
    description="I will say whatever you want me to say"
)
async def confession(interaction: discord.Interaction, message: str):

    # The "message: str" parameter creates a text input field
    # Discord asks the user to enter a message

    # Send the user's text back to the channel
    await interaction.response.send_message(
        f'{interaction.user} wants to say: {message}'
    )

@client.tree.command(

    # Command name
    name="embed",

    # Description shown in Discord
    description="embed demo"
)
async def embed(interaction: discord.Interaction):

    # Create an embed object
    embed = discord.Embed(
        title="try me bruh",
        description="click the title to see something intresting",
        url="https://media.makeameme.org/created/congrats-you-are-c554225476.jpg",
        color=discord.Color.blue(),
        timestamp=discord.utils.utcnow()

    )
    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1518987605675348059/1519286351458078740/ChatGPT_Image_Jun_22_2026_02_48_26_PM.png?ex=6a3d012d&is=6a3bafad&hm=400d8b6fed70b7360cc08ab81ed31ed6bab0f47c6853ec66b6dd9d8ba1f81eb0&")
    embed.set_image(url="https://cdn.discordapp.com/attachments/1518987605675348059/1519285140226965524/ChatGPT_Image_Jun_22_2026_03_09_18_PM.png?ex=6a3d000c&is=6a3bae8c&hm=1c76d1056f861923648878abf869c2f844cd2203c1df34a07b63377cd44b86d3&")
    embed.set_footer(text="created by kaiser")
    embed.set_author(name=interaction.user.name, icon_url=interaction.user.avatar.url)

    # Add a field to the embed
    embed.add_field(name="Field 1", value="this is just a demo", inline=False)
    embed.add_field(name="Field 2", value="This is another demo field.", inline=False)

    # Send the embed to the channel
    await interaction.response.send_message(embed=embed)

class View(discord.ui.View):

    def __init__(self, target_user):
        super().__init__()
        self.target_user = target_user

    @discord.ui.button(label="yes", style=discord.ButtonStyle.green, emoji="✅")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user != self.target_user:
            await interaction.response.send_message(
                "❌ This proposal isn't for you!",
                ephemeral=True
            )
            return
    
        await interaction.response.send_message(
            "congratulations you are a couple now"
        )

    @discord.ui.button(label="no", style=discord.ButtonStyle.red, emoji="❌")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user != self.target_user:
            await interaction.response.send_message(
                "❌ This proposal isn't for you!",
                ephemeral=True
            )
            return
    
        await interaction.response.send_message(
           f"aw! better luck next time, {interaction.user.name} rejected the proposal"
        )




@client.tree.command(
    name="propose",
    description="propose to someone"
)


async def propose(interaction: discord.Interaction, user: discord.User):
    await interaction.response.send_message(
        f"Hey {user.mention}! {interaction.user.name} wants to propose to you!",
        view=View(user)
    )

#2truth and 1 lie---------------------------------------------------------------------------------------------------------------------------------------------


import random

class Menu(discord.ui.Select):
    def __init__(self, truth1, truth2, lie):

        choices = [
            ("Truth", truth1),
            ("Truth", truth2),
            ("Lie", lie)
        ]

        random.shuffle(choices)

        self.answers = choices  # Save them so we know which is the lie

        options = [
            discord.SelectOption(label=text)
            for _, text in choices
        ]

        super().__init__(
            placeholder="Choose the lie...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        selected = self.values[0]

        # Find which choice the user selected
        for kind, text in self.answers:
            if text == selected:
                if kind == "Lie":
                    await interaction.response.send_message(
                        f"✅ Correct! **{selected}** was the lie."
                    )
                else:
                    await interaction.response.send_message(
                        f"❌ Wrong! **{selected}** was actually a truth."
                    )
                return

class menuView(discord.ui.View):
    def __init__(self, truth1, truth2, lie):
        super().__init__()
        self.add_item(Menu(truth1, truth2, lie))


@client.tree.command(
    name="2truths1lie",
    description="Play 2 Truths and 1 Lie"
)
async def two_truths_and_a_lie(
    interaction: discord.Interaction,
    truth1: str,
    truth2: str,
    lie: str
):

    view = discord.ui.View()
    view.add_item(Menu(truth1, truth2, lie))

    await interaction.response.send_message(
        f"Find the lie told by {interaction.user.mention}:",
        view=view
    )

#----------------------------------------------------------------------------------------------------------------------------------------------------


from discord import app_commands

@client.tree.command(name="ai", description="Ask SealGPT anything!")
@app_commands.describe(prompt="Your question for SealGPT")
async def ai(interaction: discord.Interaction, prompt: str):

    await interaction.response.defer()  # Acknowledge the command to avoid timeout

    try:
        response = await ask_gemini(prompt)
    except Exception:
        try:
            response = await ask_openrouter(prompt)
        except Exception:
            response = await ask_groq(prompt)

    await interaction.followup.send(response)

SYSTEM_PROMPT = """
You are SealGPT, an AI assistant created by Kaiser.

Your personality:
- Helpful
- Gentle
- Friendly
- Respectful
- Honest
- Clear and informative

Always answer as SealGPT and assist users to the best of your ability.
If you are unsure of a factual answer or lack enough information, say that you don't know instead of guessing. Do not invent people, companies, dates, or facts.
"""

async def ask_groq(prompt):
    response = groq.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


async def ask_openrouter(prompt):
    response = openrouter.chat.completions.create(
        model="openai/gpt-oss-120b:free",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


async def ask_gemini(prompt):
    response = gemini.models.generate_content(
        model="gemini-2.5-flash",
        config={
            "system_instruction": SYSTEM_PROMPT
        },
        contents=prompt
    )

    return response.text


# Start the bot and connect to Discord
# Token is read from the DISCORD_TOKEN environment variable
client.run(os.environ["DISCORD_TOKEN"])

#memory----------------------------------------------------------------------------------------------------------
#int(input(enter the promt of that))


const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const fs = require('fs');
const path = require('path');

const DATA_DIR = './data'; //
const TARGET_GROUP = 'Bot data uploads'; 

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        handleSIGINT: false,
        args: ['--no-sandbox']
    }
});

client.on('qr', (qr) => qrcode.generate(qr, {small: true}));

client.on('ready', () => {
    console.log('Campus Brain Bot is active and filtering for:', TARGET_GROUP);
});

client.on('message', async (msg) => {
    const chat = await msg.getChat();
    
    // FILTER: Only listen to the specific group
    if (chat.name !== TARGET_GROUP) return;

    // 1. Get Sender Name and IST Timestamp
    const contact = await msg.getContact();
    const senderName = (contact.pushname || contact.name || "User").replace(/[^a-z0-9]/gi, '_');

    const now = new Date();
    const istOptions = { timeZone: 'Asia/Kolkata', hour12: false };
    
    // Format: DD-MM-YYYY
    const dateStr = now.toLocaleDateString('en-GB', { ...istOptions, day: '2-digit', month: '2-digit', year: 'numeric' }).replace(/\//g, '-');
    // Format: HH-mm-ss
    const timeStr = now.toLocaleTimeString('en-GB', { ...istOptions, hour: '2-digit', minute: '2-digit', second: '2-digit' }).replace(/:/g, '-');

    const customFileNameBase = `${senderName}_${timeStr}_${dateStr}`;

    // 2. Handle Text Messages
    if (msg.body && !msg.hasMedia) {
        const textPath = path.join(DATA_DIR, `${customFileNameBase}.txt`);
        fs.writeFileSync(textPath, msg.body);
        console.log(`Saved text: ${customFileNameBase}.txt`);
        msg.reply(`✅ Text saved as: ${customFileNameBase}.txt`);
    }

    // 3. Handle Media (Photos, PDFs, etc.)
    if (msg.hasMedia) {
        try {
            const media = await msg.downloadMedia();
            if (!media) return;

            const extension = media.mimetype.split('/')[1].split(';')[0]; 
            const fileName = `${customFileNameBase}.${extension}`;
            const filePath = path.join(DATA_DIR, fileName);

            fs.writeFileSync(filePath, media.data, 'base64');
            console.log(`Saved media: ${fileName}`);
            
            msg.reply(`📂 Saved as: ${fileName}`);
        } catch (err) {
            console.error("Download failed:", err.message);
            msg.reply("❌ Error saving file.");
        }
    }
});

client.initialize();
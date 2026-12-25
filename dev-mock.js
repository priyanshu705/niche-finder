// Starts the local server with fixed sample answers. Works the same on Windows, macOS and Linux.
process.env.MOCK = '1';
require('./server');

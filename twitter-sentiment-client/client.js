const grpc = require("@grpc/grpc-js");
const protoLoader = require("@grpc/proto-loader");
const path = require("path");

// Load the same .proto file
const packageDef = protoLoader.loadSync(
  path.join(__dirname, "sentiment.proto"),
  {
    keepCase: true,
    longs: String,
    enums: String,
    defaults: true,
    oneofs: true,
  },
);

const proto = grpc.loadPackageDefinition(packageDef).sentiment;

// Connect to Python server
const client = new proto.SentimentService(
  "localhost:50051",
  grpc.credentials.createInsecure(),
);

// Classify function — returns a Promise
function classifyComment(text) {
  return new Promise((resolve, reject) => {
    client.Classify({ text }, (error, response) => {
      if (error) reject(error);
      else resolve(response);
    });
  });
}

// Test it
async function main() {
  const comments = [
    "This airline is absolutely terrible, lost my bag again",
    "Flight was on time, great experience!",
    "Flight departs at 6pm",
  ];

  for (const comment of comments) {
    const result = await classifyComment(comment);
    console.log(`Comment: ${comment}`);
    console.log(`Sentiment: ${result.label}`);
    console.log(`Confidence: ${(result.confidence * 100).toFixed(2)}%`);
    console.log("---");
  }
}

main();

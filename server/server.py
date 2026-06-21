import sys
sys.path.append('../proto')

import grpc
from concurrent import futures
import joblib
import re
import sentiment_pb2
import sentiment_pb2_grpc

# Load saved model artifacts
model = joblib.load('sentiment_model.pkl')
vectorizer = joblib.load('tfidf_vectorizer.pkl')
le = joblib.load('label_encoder.pkl')

def clean_text(text):
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#\w+', '', text)
    text = re.sub(r'[^a-z\s]', '', text)
    text = ' '.join(text.split())
    return text

class SentimentServicer(sentiment_pb2_grpc.SentimentServiceServicer):
    def Classify(self, request, context):
        cleaned = clean_text(request.text)
        vector = vectorizer.transform([cleaned])
        prediction = model.predict(vector)[0]
        probability = model.predict_proba(vector)[0]

        label = le.inverse_transform([prediction])[0]  # gives "negative" etc
        confidence = float(max(probability))

        return sentiment_pb2.SentimentResponse(
            label=label,
            confidence=confidence
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    sentiment_pb2_grpc.add_SentimentServiceServicer_to_server(SentimentServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("gRPC server running on port 50051")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()
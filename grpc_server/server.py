from concurrent import futures
import grpc
import json
import os

import glossary_pb2
import glossary_pb2_grpc

DATA_PATH = "glossary_data.json"

class GlossaryService(glossary_pb2_grpc.GlossaryServicer):
    def __init__(self):
        # ensure data file exists
        if not os.path.exists(DATA_PATH):
            with open(DATA_PATH, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False)
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            self.terms = json.load(f)

    def save(self):
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(self.terms, f, indent=2, ensure_ascii=False)

    def ListTerms(self, request, context):
        offset = int(request.offset or 0)
        limit = int(request.limit or 0)
        if limit and limit > 0:
            sel = self.terms[offset: offset + limit]
        else:
            sel = self.terms[offset:]
        terms_msgs = []
        for t in sel:
            terms_msgs.append(glossary_pb2.Term(
                id=t.get("id", ""),
                term=t.get("term", ""),
                definition=t.get("definition", ""),
                sources=list(t.get("sources", [])),
                related_ids=list(t.get("related_ids", []))
            ))
        return glossary_pb2.ListTermsResponse(terms=terms_msgs)

    def GetTerm(self, request, context):
        for t in self.terms:
            if t["id"] == request.id:
                return glossary_pb2.Term(
                    id=t.get("id", ""),
                    term=t.get("term", ""),
                    definition=t.get("definition", ""),
                    sources=list(t.get("sources", [])),
                    related_ids=list(t.get("related_ids", []))
                )
        context.abort(grpc.StatusCode.NOT_FOUND, "Term not found")

    def AddTerm(self, request, context):
        # request.term is a Term message
        incoming = request.term
        new_id = str(len(self.terms) + 1)
        term = {
            "id": new_id,
            "term": incoming.term,
            "definition": incoming.definition,
            "sources": list(incoming.sources),
            "related_ids": list(incoming.related_ids)
        }
        self.terms.append(term)
        self.save()
        return glossary_pb2.AddTermResponse(ok=True, message="Term added")

    def UpdateTerm(self, request, context):
        # request.term is a Term message
        incoming = request.term
        for t in self.terms:
            if t["id"] == incoming.id:
                t.update({
                    "term": incoming.term,
                    "definition": incoming.definition,
                    "sources": list(incoming.sources),
                    "related_ids": list(incoming.related_ids)
                })
                self.save()
                return glossary_pb2.UpdateTermResponse(ok=True, message="Term updated")
        context.abort(grpc.StatusCode.NOT_FOUND, "Term not found")

    def DeleteTerm(self, request, context):
        term_id = request.id
        for i, t in enumerate(self.terms):
            if t["id"] == term_id:
                self.terms.pop(i)
                self.save()
                return glossary_pb2.DeleteTermResponse(ok=True, message="Term deleted")
        context.abort(grpc.StatusCode.NOT_FOUND, "Term not found")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    glossary_pb2_grpc.add_GlossaryServicer_to_server(GlossaryService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("gRPC server running on port 50051...")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()

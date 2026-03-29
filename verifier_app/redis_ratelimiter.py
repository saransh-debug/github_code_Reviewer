from rest_framework.exceptions import Throttled
import redis 

from rest_framework.response import Response
redis_client = redis.StrictRedis(host='localhost', port=6379, db=0 , decode_responses=True)
def RedisRateLimiter(max_request:int , time_period:int):
    def decorator(func):
        def wrapper(self , request , *args , **kwargs):
            client_id = request.user.id if request.user.is_authenticated else request.META.get("REMOTE_ADDR")
            path = request.path
            client_key = f"rate_limit:{client_id}:{path}"
            curr_requests = redis_client.get(client_key)
            
            print(curr_requests)
            
            if curr_requests is None:
                redis_client.set(client_key , 1 , ex=time_period)
            elif int(curr_requests)<max_request:
                redis_client.incr(client_key)
            else:
                retry_after = redis_client.ttl(client_key)
                raise Throttled(detail=f"Your request has been rate limited . retry after {retry_after} seconds")
            return func(self , request , *args , **kwargs)
        return wrapper
    return decorator
    

            
            
    
    
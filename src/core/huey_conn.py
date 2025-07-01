
from huey import RedisHuey

huey_conn = RedisHuey("ValidatorQueue", url="redis://localhost")

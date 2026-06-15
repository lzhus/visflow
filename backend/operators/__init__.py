from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register, get_operator, list_definitions, get_categories

# 导入所有算子模块以触发 @register 装饰器
from . import blur
from . import threshold
from . import morphology
from . import edge
from . import color
from . import transform
from . import arithmetic
from . import measurement
from . import hough
from . import features
from . import enhance
from . import bg_diff
from . import logic

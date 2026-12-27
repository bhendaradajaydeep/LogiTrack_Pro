from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from config import COLORS
def draw_bar_chart(parent,labels,values,title):
    fig=Figure(figsize=(5,2.25),dpi=100,facecolor="white"); ax=fig.add_subplot(111)
    ax.bar(labels,values,color="#2878D0",width=.62); ax.set_title(title,loc="left",fontsize=11,fontweight="bold",color=COLORS["text"])
    ax.spines[["top","right","left"]].set_visible(False); ax.grid(axis="y",alpha=.18); ax.tick_params(labelsize=8)
    fig.tight_layout(); canvas=FigureCanvasTkAgg(fig,master=parent); canvas.draw()
    canvas.get_tk_widget().pack(fill="both",expand=True); return canvas

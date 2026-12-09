#if DEBUG && (ANDROID || IOS || MACCATALYST || WINDOWS)
using Microsoft.Maui.DevFlow.Agent;
#endif
using Microsoft.Extensions.Logging;
using PlayWithSQLITE.Services;
using PlayWithSQLITE.ViewModels;
using PlayWithSQLITE.Views;

namespace PlayWithSQLITE
{
	public static class MauiProgram
	{
		public static MauiApp CreateMauiApp()
		{
			var builder = MauiApp.CreateBuilder();
			builder
				.UseMauiApp<App>()
				.ConfigureFonts(fonts =>
				{
					fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
					fonts.AddFont("OpenSans-Semibold.ttf", "OpenSansSemibold");
				})
				.RegisterViewModels()
				.RegisterViews();

			// שירות מסד הנתונים — Singleton (מופע יחיד משותף לכל חיי האפליקציה)
			builder.Services.AddSingleton<IDatabaseService, DatabaseService>();

#if DEBUG
			builder.Logging.AddDebug();
#endif

#if DEBUG && (ANDROID || IOS || MACCATALYST || WINDOWS)
			builder.AddMauiDevFlowAgent();
#endif
			return builder.Build();
		}

		private static MauiAppBuilder RegisterViewModels(this MauiAppBuilder builder)
		{
			// ViewModels (מופע חדש בכל בקשה — Transient)
			builder.Services.AddTransient<StudentsViewModel>();
			builder.Services.AddTransient<CoursesViewModel>();
			builder.Services.AddTransient<TeachersViewModel>();
			builder.Services.AddTransient<ReportsViewModel>();

			return builder;
		}

		private static MauiAppBuilder RegisterViews(this MauiAppBuilder builder)
		{
			// Pages (מופע חדש בכל ניווט — Transient)
			builder.Services.AddTransient<StudentsPage>();
			builder.Services.AddTransient<CoursesPage>();
			builder.Services.AddTransient<TeachersPage>();
			builder.Services.AddTransient<ReportsPage>();

			return builder;
		}
	}
}
